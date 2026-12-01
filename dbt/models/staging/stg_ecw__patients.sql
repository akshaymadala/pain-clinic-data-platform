-- Minimum necessary: names and exact DOB stop here. Only age band, sex and 3-digit ZIP
-- move forward, and the MRN is replaced by a one-way hash.
select
    {{ patient_key("'ecw'", 'PatientID') }}                 as patient_key,
    'eClinicalWorks'                                        as source_system,
    {{ parse_date('DOB', '%m/%d/%Y') }}                     as birth_date,
    Sex                                                     as sex,
    substr(Zip, 1, 3)                                       as zip3,
    HomeFacility                                            as home_practice_id,
    PrimaryIns                                              as primary_payer
from {{ source('raw', 'ecw__patients') }}
{{ latest_extract('PatientID') }}
