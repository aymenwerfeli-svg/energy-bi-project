from datetime import datetime, timedelta

from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator

default_args = {
    "owner": "energy-bi",
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="energy_bi_pipeline",
    default_args=default_args,
    description="EIA to Snowflake to dbt Energy BI pipeline",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["energy", "bi", "snowflake", "dbt"],
) as dag:

    extract_region = BashOperator(
        task_id="extract_region",
        bash_command="python src/exploration_eia.py",
        cwd="/opt/energy-bi",
    )

    extract_fuel = BashOperator(
        task_id="extract_fuel",
        bash_command="python src/exploration_carburant.py",
        cwd="/opt/energy-bi",
    )

    load_snowflake = BashOperator(
        task_id="load_snowflake",
        bash_command="python src/load_snowflake.py",
        cwd="/opt/energy-bi",
    )

    dbt_staging = BashOperator(
        task_id="dbt_staging",
        bash_command=(
            "export DBT_PROFILES_DIR=/opt/energy-bi/energy_bi_dbt "
            "&& dbt run --select path:models/staging"
        ),
        cwd="/opt/energy-bi/energy_bi_dbt",
    )

    dbt_business = BashOperator(
        task_id="dbt_business_ready",
        bash_command=(
            "export DBT_PROFILES_DIR=/opt/energy-bi/energy_bi_dbt "
            "&& dbt run --select path:models/business_ready"
        ),
        cwd="/opt/energy-bi/energy_bi_dbt",
    )

    dbt_tests = BashOperator(
        task_id="dbt_tests",
        bash_command=(
            "export DBT_PROFILES_DIR=/opt/energy-bi/energy_bi_dbt "
            "&& dbt test"
        ),
        cwd="/opt/energy-bi/energy_bi_dbt",
    )

    (
        extract_region
        >> extract_fuel
        >> load_snowflake
        >> dbt_staging
        >> dbt_business
        >> dbt_tests
    )
