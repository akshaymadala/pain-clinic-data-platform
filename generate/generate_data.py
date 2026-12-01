"""
Generate synthetic source-system extracts for a multi-site pain management group.

Everything here is FAKE. No real patients, providers or practices. The goal is to
mimic the *shape* of real extracts so the pipeline has realistic problems to solve:

  * eClinicalWorks (Georgia practices)   -> PascalCase columns, separate date/time
  * AdvancedMD     (Tennessee/Mississippi) -> snake_case columns, combined timestamps
  * ReferralMD     (all practices)       -> referral intake and scheduling

Files are written as weekly extracts:
    data/landing/<source>/<entity>/<entity>_<YYYY-MM-DD>.csv

Usage:
    python generate/generate_data.py                 # 26 weeks of history
    python generate/generate_data.py --weeks 4
    python generate/generate_data.py --inject-drift  # rename a column in the latest
                                                     # eCW extract to demo alerting
"""
from __future__ import annotations

import argparse
import shutil
from datetime import date, datetime, time, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LANDING = ROOT / "data" / "landing"
SEED = 42
END_DATE = date(2026, 11, 29)  # last Sunday of the extract window

PRACTICES = [
    # practice_id, name, region, state, source system
    ("GA-ATL-N", "North Atlanta Spine & Pain", "Georgia", "GA", "ecw"),
    ("GA-ATL-S", "South Metro Pain Center", "Georgia", "GA", "ecw"),
    ("GA-SAV", "Coastal Pain & Wellness", "Georgia", "GA", "ecw"),
    ("TN-MEM", "Mid-South Neurospine", "Tennessee", "TN", "amd"),
    ("MS-SOU", "DeSoto Pain Specialists", "Mississippi", "MS", "amd"),
    ("TN-NSH", "Music City Pain Institute", "Tennessee", "TN", "amd"),
]

# Common interventional pain CPT codes with illustrative charge amounts (not real fee schedules)
CPT = [
    ("99203", "New patient office visit, low", 210.0, "E/M"),
    ("99204", "New patient office visit, moderate", 320.0, "E/M"),
    ("99213", "Established office visit, low", 140.0, "E/M"),
    ("99214", "Established office visit, moderate", 205.0, "E/M"),
    ("64483", "Transforaminal epidural injection, lumbar", 980.0, "Procedure"),
    ("62323", "Interlaminar epidural injection, lumbar", 760.0, "Procedure"),
    ("64493", "Facet joint injection, lumbar", 690.0, "Procedure"),
    ("64635", "Radiofrequency ablation, lumbar facet", 1850.0, "Procedure"),
    ("20610", "Major joint injection", 260.0, "Procedure"),
    ("63650", "Spinal cord stimulator trial lead", 4200.0, "Procedure"),
]
ORDER_TYPES = [
    ("MRI Lumbar Spine", "Imaging"), ("X-Ray Lumbar Spine", "Imaging"),
    ("Urine Drug Screen", "Lab"), ("Comprehensive Metabolic Panel", "Lab"),
    ("Physical Therapy Referral", "Therapy"), ("EMG/NCS", "Diagnostics"),
]
PAYERS = [
    ("Medicare", 0.30), ("Blue Cross Blue Shield", 0.22), ("UnitedHealthcare", 0.14),
    ("Aetna", 0.10), ("Humana Medicare Advantage", 0.10), ("Medicaid", 0.08),
    ("Workers Comp", 0.04), ("Self Pay", 0.02),
]
PAYER_RATE = {  # share of charge typically paid
    "Medicare": 0.42, "Blue Cross Blue Shield": 0.58, "UnitedHealthcare": 0.55,
    "Aetna": 0.57, "Humana Medicare Advantage": 0.44, "Medicaid": 0.31,
    "Workers Comp": 0.70, "Self Pay": 0.25,
}
DENIAL_REASONS = ["Prior authorization missing", "Medical necessity", "Eligibility",
                  "Coding error", "Timely filing"]
DENIAL_WEIGHTS = [0.38, 0.24, 0.18, 0.13, 0.07]
# Practice-level no-show rates differ in real life (patient mix, reminder process, distance)
NO_SHOW_RATE = {"GA-ATL-N": 0.06, "GA-ATL-S": 0.11, "GA-SAV": 0.08,
                "TN-MEM": 0.13, "MS-SOU": 0.09, "TN-NSH": 0.05}
FIRST = ["James", "Mary", "Robert", "Patricia", "John", "Jennifer", "Michael", "Linda",
         "David", "Elizabeth", "William", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
         "Thomas", "Sarah", "Charles", "Karen", "Aisha", "Carlos", "Mei", "Priya", "Andre"]
LAST = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Wilson", "Anderson", "Taylor", "Thomas", "Moore",
        "Jackson", "Martin", "Lee", "Patel", "Nguyen", "Walker", "Hall", "Young"]
REFERRAL_SOURCES = ["Primary Care", "Orthopedics", "Neurology", "Urgent Care",
                    "Chiropractic", "Self-Referral", "Emergency Dept"]


def build_dimensions(rng: np.random.Generator):
    providers = []
    npi = 1_234_500_000
    for pid, *_ in PRACTICES:
        for i in range(rng.integers(2, 5)):
            npi += int(rng.integers(11, 97))
            providers.append({
                "provider_npi": str(npi),
                "provider_name": f"Dr. {rng.choice(FIRST)} {rng.choice(LAST)}",
                "credential": rng.choice(["MD", "DO", "MD", "NP", "PA"]),
                "practice_id": pid,
            })
    providers = pd.DataFrame(providers)

    n_pat = 7000
    patients = pd.DataFrame({
        "patient_id": [f"P{100000 + i}" for i in range(n_pat)],
        "first_name": rng.choice(FIRST, n_pat),
        "last_name": rng.choice(LAST, n_pat),
        "dob": [date(1940, 1, 1) + timedelta(days=int(d)) for d in rng.integers(0, 365 * 62, n_pat)],
        "sex": rng.choice(["F", "M"], n_pat, p=[0.56, 0.44]),
        "zip": rng.choice(["30040", "30041", "30303", "30349", "31401", "38103",
                           "38671", "37203", "37211", "30097"], n_pat),
        "home_practice": rng.choice([p[0] for p in PRACTICES], n_pat,
                                    p=[0.22, 0.18, 0.12, 0.2, 0.13, 0.15]),
        "payer": rng.choice([p[0] for p in PAYERS], n_pat, p=[p[1] for p in PAYERS]),
    })
    return providers, patients


def build_facts(rng, providers, patients, start: date, end: date):
    """Appointments -> visits -> orders + charges -> claims/payments, plus referrals."""
    appts, orders, charges, referrals = [], [], [], []
    appt_seq, ord_seq, chg_seq, ref_seq = 500000, 900000, 300000, 70000
    days = (end - start).days + 1
    seen_patients: set[str] = set()

    for d_off in range(days):
        day = start + timedelta(days=d_off)
        if day.weekday() >= 5:
            continue
        for pid, _, _, _, _ in PRACTICES:
            prov = providers[providers.practice_id == pid]
            pats = patients[patients.home_practice == pid]
            n = int(rng.poisson(26 * len(prov) / 3))
            for _ in range(n):
                p = pats.iloc[int(rng.integers(0, len(pats)))]
                pr = prov.iloc[int(rng.integers(0, len(prov)))]
                new_pt = p.patient_id not in seen_patients
                vtype = "New Patient" if new_pt else rng.choice(
                    ["Follow Up", "Procedure", "Follow Up", "Procedure", "Telehealth"])
                slot = time(8 + int(rng.integers(0, 9)), int(rng.choice([0, 15, 30, 45])))
                booked = day - timedelta(days=int(rng.integers(1, 35)))
                ns = NO_SHOW_RATE[pid] * (1.6 if vtype == "New Patient" else 1.0)
                status = rng.choice(["Completed", "No Show", "Cancelled"],
                                    p=[0.90 - ns, ns, 0.10])
                appt_seq += 1
                appts.append({
                    "appointment_id": appt_seq, "patient_id": p.patient_id,
                    "provider_npi": pr.provider_npi, "practice_id": pid,
                    "appt_date": day, "appt_time": slot, "booked_date": booked,
                    "visit_type": vtype, "status": status,
                })
                if status != "Completed":
                    continue
                seen_patients.add(p.patient_id)

                # orders
                for _ in range(int(rng.poisson(0.6))):
                    ord_seq += 1
                    o = ORDER_TYPES[int(rng.integers(0, len(ORDER_TYPES)))]
                    res_days = int(rng.integers(1, 15))
                    orders.append({
                        "order_id": ord_seq, "appointment_id": appt_seq,
                        "patient_id": p.patient_id, "provider_npi": pr.provider_npi,
                        "practice_id": pid, "order_date": day, "order_name": o[0],
                        "order_category": o[1],
                        "order_status": rng.choice(["Resulted", "Open", "Cancelled"],
                                                   p=[0.78, 0.17, 0.05]),
                        "resulted_date": day + timedelta(days=res_days),
                    })

                # charges: one E/M + maybe a procedure
                lines = []
                if vtype == "New Patient":
                    lines.append(CPT[int(rng.integers(0, 2))])
                elif vtype == "Procedure":
                    lines.append(CPT[int(rng.integers(4, 10))])
                else:
                    lines.append(CPT[int(rng.integers(2, 4))])
                for c in lines:
                    chg_seq += 1
                    payer = p.payer
                    denied = rng.random() < (0.14 if c[3] == "Procedure" else 0.07)
                    submit = day + timedelta(days=int(rng.integers(1, 6)))
                    lag = int(rng.gamma(4, 7))
                    paid_date = submit + timedelta(days=lag)
                    paid = 0.0 if denied else round(c[2] * PAYER_RATE[payer] * rng.uniform(0.9, 1.05), 2)
                    if paid_date > end:  # still open in A/R at extract time
                        paid_date, paid = None, 0.0
                    charges.append({
                        "charge_id": chg_seq, "appointment_id": appt_seq,
                        "patient_id": p.patient_id, "provider_npi": pr.provider_npi,
                        "practice_id": pid, "service_date": day, "cpt_code": c[0],
                        "cpt_description": c[1], "charge_amount": c[2], "units": 1,
                        "payer_name": payer, "claim_submitted_date": submit,
                        "claim_status": "Denied" if denied else ("Paid" if paid_date else "Submitted"),
                        "denial_reason": rng.choice(DENIAL_REASONS, p=DENIAL_WEIGHTS) if denied else None,
                        "payment_date": paid_date if not denied else None,
                        "payment_amount": paid,
                        "adjustment_amount": round(c[2] - paid, 2) if paid_date and not denied else 0.0,
                    })

            # referrals arriving that day
            for _ in range(int(rng.poisson(5))):
                ref_seq += 1
                p = pats.iloc[int(rng.integers(0, len(pats)))]
                status = rng.choice(["Scheduled", "Pending Contact", "Declined", "Unable to Reach"],
                                    p=[0.68, 0.14, 0.08, 0.10])
                sched = day + timedelta(days=int(rng.gamma(2, 3))) if status == "Scheduled" else None
                if sched and sched > end:
                    sched, status = None, "Pending Contact"
                referrals.append({
                    "referral_id": f"R{ref_seq}", "patient_id": p.patient_id,
                    "practice_id": pid, "received_date": day,
                    "referral_source": rng.choice(REFERRAL_SOURCES, p=[0.38, 0.17, 0.12, 0.08, 0.07, 0.1, 0.08]),
                    "referring_provider": f"Dr. {rng.choice(FIRST)} {rng.choice(LAST)}",
                    "reason": rng.choice(["Low back pain", "Neck pain", "Radiculopathy",
                                          "Knee pain", "Neuropathy", "Post-laminectomy syndrome"]),
                    "status": status, "scheduled_date": sched,
                })
    return (pd.DataFrame(appts), pd.DataFrame(orders), pd.DataFrame(charges),
            pd.DataFrame(referrals))


# ---------- source-specific shaping (each vendor exports differently) ----------

def to_ecw(df: pd.DataFrame, entity: str) -> pd.DataFrame:
    if entity == "appointments":
        return pd.DataFrame({
            "ApptID": df.appointment_id, "PatientID": df.patient_id,
            "ProviderNPI": df.provider_npi, "FacilityCode": df.practice_id,
            "ApptDate": pd.to_datetime(df.appt_date).dt.strftime("%m/%d/%Y"),
            "ApptTime": [t.strftime("%I:%M %p") for t in df.appt_time],
            "CreatedDate": pd.to_datetime(df.booked_date).dt.strftime("%m/%d/%Y"),
            "VisitType": df.visit_type.str.upper(), "VisitStatus": df.status.map(
                {"Completed": "CHK", "No Show": "N/S", "Cancelled": "CANC"}),
        })
    if entity == "orders":
        return pd.DataFrame({
            "OrderID": df.order_id, "EncounterID": df.appointment_id,
            "PatientID": df.patient_id, "OrderingNPI": df.provider_npi,
            "FacilityCode": df.practice_id,
            "OrderDate": pd.to_datetime(df.order_date).dt.strftime("%m/%d/%Y"),
            "OrderName": df.order_name, "OrderType": df.order_category,
            "OrderStatus": df.order_status,
            "ResultDate": pd.to_datetime(df.resulted_date).dt.strftime("%m/%d/%Y")
                .where(df.order_status == "Resulted"),
        })
    if entity == "charges":
        return pd.DataFrame({
            "ChargeID": df.charge_id, "EncounterID": df.appointment_id,
            "PatientID": df.patient_id, "RenderingNPI": df.provider_npi,
            "FacilityCode": df.practice_id,
            "DOS": pd.to_datetime(df.service_date).dt.strftime("%m/%d/%Y"),
            "CPT": df.cpt_code, "CPTDesc": df.cpt_description,
            "ChargeAmt": df.charge_amount, "Units": df.units,
            "PrimaryIns": df.payer_name,
            "ClaimDate": pd.to_datetime(df.claim_submitted_date).dt.strftime("%m/%d/%Y"),
            "ClaimStatus": df.claim_status, "DenialReason": df.denial_reason,
            "PmtDate": pd.to_datetime(df.payment_date).dt.strftime("%m/%d/%Y"),
            "PmtAmt": df.payment_amount, "AdjAmt": df.adjustment_amount,
        })
    if entity == "patients":
        return pd.DataFrame({
            "PatientID": df.patient_id, "FirstName": df.first_name, "LastName": df.last_name,
            "DOB": pd.to_datetime(df.dob).dt.strftime("%m/%d/%Y"), "Sex": df.sex,
            "Zip": df.zip, "HomeFacility": df.home_practice, "PrimaryIns": df.payer,
        })
    if entity == "providers":
        return pd.DataFrame({
            "NPI": df.provider_npi, "ProviderName": df.provider_name,
            "Credential": df.credential, "FacilityCode": df.practice_id,
        })
    raise ValueError(entity)


def to_amd(df: pd.DataFrame, entity: str) -> pd.DataFrame:
    if entity == "appointments":
        ts = [datetime.combine(d, t) for d, t in zip(df.appt_date, df.appt_time)]
        return pd.DataFrame({
            "appointment_id": "AMD-" + df.appointment_id.astype(str),
            "chart_number": df.patient_id, "provider_npi": df.provider_npi,
            "location_code": df.practice_id,
            "appt_start": pd.Series(ts).dt.strftime("%Y-%m-%dT%H:%M:%S"),
            "booked_at": pd.to_datetime(df.booked_date).dt.strftime("%Y-%m-%d"),
            "appt_type": df.visit_type, "appt_status": df.status.map(
                {"Completed": "Checked Out", "No Show": "No Show", "Cancelled": "Cancelled"}),
        })
    if entity == "orders":
        return pd.DataFrame({
            "order_id": "AMD-" + df.order_id.astype(str),
            "visit_id": "AMD-" + df.appointment_id.astype(str),
            "chart_number": df.patient_id, "ordering_npi": df.provider_npi,
            "location_code": df.practice_id,
            "ordered_on": pd.to_datetime(df.order_date).dt.strftime("%Y-%m-%d"),
            "order_description": df.order_name, "order_category": df.order_category,
            "status": df.order_status.str.lower(),
            "resulted_on": pd.to_datetime(df.resulted_date).dt.strftime("%Y-%m-%d")
                .where(df.order_status == "Resulted"),
        })
    if entity == "charges":
        return pd.DataFrame({
            "charge_id": "AMD-" + df.charge_id.astype(str),
            "visit_id": "AMD-" + df.appointment_id.astype(str),
            "chart_number": df.patient_id, "rendering_npi": df.provider_npi,
            "location_code": df.practice_id,
            "service_date": pd.to_datetime(df.service_date).dt.strftime("%Y-%m-%d"),
            "procedure_code": df.cpt_code, "procedure_description": df.cpt_description,
            "fee": df.charge_amount, "units": df.units, "carrier": df.payer_name,
            "claim_sent_date": pd.to_datetime(df.claim_submitted_date).dt.strftime("%Y-%m-%d"),
            "claim_status": df.claim_status.str.lower(), "denial_reason": df.denial_reason,
            "paid_date": pd.to_datetime(df.payment_date).dt.strftime("%Y-%m-%d"),
            "paid_amount": df.payment_amount, "adjustment": df.adjustment_amount,
        })
    if entity == "patients":
        return pd.DataFrame({
            "chart_number": df.patient_id, "first_name": df.first_name,
            "last_name": df.last_name,
            "birth_date": pd.to_datetime(df.dob).dt.strftime("%Y-%m-%d"), "gender": df.sex,
            "zip_code": df.zip, "home_location": df.home_practice, "primary_carrier": df.payer,
        })
    if entity == "providers":
        return pd.DataFrame({
            "npi": df.provider_npi, "full_name": df.provider_name,
            "credential": df.credential, "location_code": df.practice_id,
        })
    raise ValueError(entity)


def to_referralmd(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "referral_id": df.referral_id, "patient_mrn": df.patient_id,
        "receiving_location": df.practice_id,
        "received_at": pd.to_datetime(df.received_date).dt.strftime("%Y-%m-%d"),
        "referral_source_type": df.referral_source, "referring_provider": df.referring_provider,
        "reason_for_referral": df.reason, "referral_status": df.status,
        "appointment_scheduled_for": pd.to_datetime(df.scheduled_date).dt.strftime("%Y-%m-%d"),
    })


def write_weekly(df: pd.DataFrame, date_col: str, source: str, entity: str,
                 week_ends: list[date]):
    out = LANDING / source / entity
    out.mkdir(parents=True, exist_ok=True)
    d = pd.to_datetime(df[date_col]).dt.date
    prev = date.min
    for we in week_ends:
        chunk = df[(d > prev) & (d <= we)]
        prev = we
        if len(chunk):
            yield out / f"{entity}_{we.isoformat()}.csv", chunk


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weeks", type=int, default=26)
    ap.add_argument("--inject-drift", action="store_true",
                    help="rename a column in the latest eCW appointments file")
    args = ap.parse_args()

    rng = np.random.default_rng(SEED)
    start = END_DATE - timedelta(weeks=args.weeks) + timedelta(days=1)
    week_ends = [start + timedelta(days=6 + 7 * i) for i in range(args.weeks)]

    if LANDING.exists():
        shutil.rmtree(LANDING)

    providers, patients = build_dimensions(rng)
    appts, orders, charges, refs = build_facts(rng, providers, patients, start, END_DATE)
    src_of = {p[0]: p[4] for p in PRACTICES}

    total = 0
    for source, shaper in (("ecw", to_ecw), ("advancedmd", to_amd)):
        key = "ecw" if source == "ecw" else "amd"
        keep = [p for p, s in src_of.items() if s == key]
        # reference data: one full snapshot per system
        for entity, df, col in (("patients", patients, "home_practice"),
                                ("providers", providers, "practice_id")):
            out = LANDING / source / entity
            out.mkdir(parents=True, exist_ok=True)
            shaped = shaper(df[df[col].isin(keep)], entity)
            shaped.to_csv(out / f"{entity}_{END_DATE.isoformat()}.csv", index=False)
            total += len(shaped)
        for entity, df, date_col in (("appointments", appts, "appt_date"),
                                     ("orders", orders, "order_date"),
                                     ("charges", charges, "service_date")):
            sub = df[df.practice_id.isin(keep)].reset_index(drop=True)
            for path, chunk in write_weekly(sub, date_col, source, entity, week_ends):
                shaped = shaper(chunk.reset_index(drop=True), entity)
                shaped.to_csv(path, index=False)
                total += len(shaped)

    for path, chunk in write_weekly(refs, "received_date", "referralmd", "referrals", week_ends):
        to_referralmd(chunk.reset_index(drop=True)).to_csv(path, index=False)
        total += len(chunk)

    if args.inject_drift:
        latest = sorted((LANDING / "ecw" / "appointments").glob("*.csv"))[-1]
        df = pd.read_csv(latest).rename(columns={"VisitStatus": "ApptStatus"})
        df.to_csv(latest, index=False)
        print(f"Injected schema drift into {latest.relative_to(ROOT)} (VisitStatus -> ApptStatus)")

    print(f"Wrote {total:,} synthetic rows to {LANDING.relative_to(ROOT)} "
          f"({start} to {END_DATE}, {args.weeks} weekly extracts)")


if __name__ == "__main__":
    main()
