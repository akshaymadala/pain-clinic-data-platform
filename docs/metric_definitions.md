# Metric definitions

One definition per metric, owned by the data governance committee. The SQL lives in
the dbt marts; the Power BI measures (`powerbi/measures.dax`) only aggregate those
columns, so every number traces back to one place. Changes go through the committee
and are recorded in the change log below.

| Metric | Definition | Grain / source | Notes |
|---|---|---|---|
| Scheduled appointments | Count of appointments on the schedule for the date, any status | `fct_appointments` | Includes no-shows and cancellations |
| Completed visits | Appointments with status Completed (checked out) | `fct_visits` | eCW `CHK`, AdvancedMD `Checked Out` |
| New patient visits | Completed visits with visit type New Patient | `fct_visits` | |
| No-show rate | No-shows ÷ scheduled appointments | `fct_appointments` | Cancellations stay in the denominator (committee decision, see log) |
| Booking lead time | Days from appointment booked to appointment date, average | `fct_appointments` | |
| Gross charges | Billed charge amount, by date of service | `fct_charges` | Not by post date |
| Collections | Payments received on charge lines | `fct_charges` | Payer payments only in this demo |
| Net collection rate | Payments ÷ (charges − contractual adjustments), paid lines | `fct_charges` | Industry target typically 95%+ |
| Denial rate | Denied charge lines ÷ all charge lines | `fct_charges` | Line-level, not claim-level |
| Open A/R | Billed amount on submitted, unpaid claims | `fct_charges` | Aged from date of service: 0-30, 31-60, 61-90, 90+ |
| Days to payment | Date of service to payment date, paid lines | `fct_charges` | |
| Referral conversion | Referrals with status Scheduled ÷ referrals received | `fct_referrals` | |
| Referral-to-visit rate | Referrals with a completed visit at the receiving practice on/after the referral date ÷ referrals received | `fct_referrals` | Joined on hashed patient key + practice |
| Days to schedule | Referral received date to scheduled appointment date | `fct_referrals` | |
| Order turnaround | Order date to result date, resulted orders | `fct_orders` | |

## Validation against source systems
- `assert_appointments_reconcile_to_source`: distinct appointments per source system in
  the raw extracts must equal `fct_appointments` exactly.
- `assert_charges_reconcile_to_source`: total gross charges from the latest extract
  rows must equal `fct_charges` to the cent.
- Before a new metric goes live, the analyst ties it out to a report run in the source
  system (e.g. an eCW appointment report for one practice and one week) and records the
  tie-out in the PR.

## Change log
| Date | Metric | Change | Approved by |
|---|---|---|---|
| 2026-11-30 | No-show rate | Keep cancellations in the denominator to match practice managers' existing report | Data governance committee (example) |
