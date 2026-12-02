{# Re-attach the Snowflake row access policy after dbt rebuilds a fact table.
   Skipped until snowflake/03_row_access_policy.sql has created the policy, and a
   no-op on DuckDB, so local and CI runs are unaffected. #}
{% macro apply_row_access_policy() %}
    {% if target.type == 'snowflake' and execute %}
        {% set found = run_query("show row access policies like 'PRACTICE_RAP' in schema pain_analytics.analytics") %}
        {% if found and found.rows | length > 0 %}
            alter table {{ this }} add row access policy pain_analytics.analytics.practice_rap on (practice_id)
        {% else %}
            select 1
        {% endif %}
    {% else %}
        select 1
    {% endif %}
{% endmacro %}
