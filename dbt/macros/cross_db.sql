{# Small cross-database helpers so the same models run on DuckDB (local/CI) and Snowflake. #}

{% macro parse_date(col, fmt) -%}
    {{ return(adapter.dispatch('parse_date')(col, fmt)) }}
{%- endmacro %}
{% macro duckdb__parse_date(col, fmt) -%}
    cast(try_strptime({{ col }}, '{{ fmt }}') as date)
{%- endmacro %}
{% macro default__parse_date(col, fmt) -%}
    {%- set sf = fmt | replace('%m','MM') | replace('%d','DD') | replace('%Y','YYYY') -%}
    try_to_date({{ col }}, '{{ sf }}')
{%- endmacro %}

{% macro parse_timestamp(col, fmt) -%}
    {{ return(adapter.dispatch('parse_timestamp')(col, fmt)) }}
{%- endmacro %}
{% macro duckdb__parse_timestamp(col, fmt) -%}
    try_strptime({{ col }}, '{{ fmt }}')
{%- endmacro %}
{% macro default__parse_timestamp(col, fmt) -%}
    {%- set sf = fmt | replace('%m','MM') | replace('%d','DD') | replace('%Y','YYYY')
                     | replace('%H','HH24') | replace('%M','MI') | replace('%S','SS')
                     | replace('%I','HH12') | replace('%p','AM') -%}
    try_to_timestamp({{ col }}, '{{ sf }}')
{%- endmacro %}

{% macro days_between(start_col, end_col) -%}
    {{ return(adapter.dispatch('days_between')(start_col, end_col)) }}
{%- endmacro %}
{% macro duckdb__days_between(start_col, end_col) -%}
    date_diff('day', {{ start_col }}, {{ end_col }})
{%- endmacro %}
{% macro default__days_between(start_col, end_col) -%}
    datediff('day', {{ start_col }}, {{ end_col }})
{%- endmacro %}

{# One-way hash so patient identifiers (MRNs) never reach the reporting layer. #}
{% macro patient_key(source_system, patient_id) -%}
    md5({{ source_system }} || '|' || {{ patient_id }})
{%- endmacro %}

{% macro latest_extract(key) -%}
    qualify row_number() over (partition by {{ key }} order by _extract_date desc, _loaded_at desc) = 1
{%- endmacro %}
