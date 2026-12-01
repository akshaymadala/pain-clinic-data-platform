{# Re-attach the Snowflake row access policy after dbt rebuilds a fact table.
   No-op on DuckDB, so local and CI runs are unaffected. #}
{% macro apply_row_access_policy() %}
    {% if target.type == 'snowflake' %}
        alter table {{ this }} add row access policy pain_analytics.analytics.practice_rap on (practice_id)
    {% else %}
        select 1
    {% endif %}
{% endmacro %}
