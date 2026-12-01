-- De-identified patient dimension: no names, MRNs or exact birth dates.
select
    patient_key,
    source_system,
    case
        when {{ days_between('birth_date', "cast('" ~ var('as_of_date') ~ "' as date)") }} / 365.25 < 40 then '18-39'
        when {{ days_between('birth_date', "cast('" ~ var('as_of_date') ~ "' as date)") }} / 365.25 < 65 then '40-64'
        else '65+' end                                      as age_band,
    sex, zip3, home_practice_id as practice_id, primary_payer
from {{ ref('int_patients_unioned') }}
