
import os
from pathlib import Path

import pandas as pd
import snowflake.connector
from dotenv import load_dotenv
from snowflake.connector.pandas_tools import write_pandas

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

FILES = {
    "REGION": BASE_DIR / "data/raw/echantillon_region.parquet",
    "CARBURANT": BASE_DIR / "data/raw/echantillon_carburant.parquet",
}


def connect_snowflake():
    return snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA"),
        role=os.getenv("SNOWFLAKE_ROLE"),
    )


def load_dataset(connection, table_name, file_path):
    print(f"\nLoading {file_path.name}...")

    df = pd.read_parquet(file_path)
    df.columns = [
        col.upper().replace("-", "_")
        for col in df.columns
    ]

    success, nchunks, nrows, output = write_pandas(
        connection,
        df,
        table_name,
        database="ENERGY_BI_DB",
        schema="RAW",
        auto_create_table=True,
        overwrite=True,
        quote_identifiers=False,
    )

    if not success:
        raise RuntimeError(f"Loading failed: {output}")

    print(f"Table: RAW.{table_name}")
    print(f"Rows loaded: {nrows}")
    print(f"Chunks: {nchunks}")


def main():
    connection = None

    try:
        print("Connecting to Snowflake...")
        connection = connect_snowflake()

        with connection.cursor() as cursor:
            cursor.execute("USE WAREHOUSE ENERGY_BI_WH")
            cursor.execute("USE DATABASE ENERGY_BI_DB")
            cursor.execute("USE SCHEMA RAW")

            cursor.execute("""
                SELECT CURRENT_USER(), CURRENT_ROLE(),
                       CURRENT_DATABASE(), CURRENT_SCHEMA(),
                       CURRENT_WAREHOUSE()
            """)

            print("Connection successful:", cursor.fetchone())

        for table_name, file_path in FILES.items():
            if not file_path.exists():
                raise FileNotFoundError(file_path)

            load_dataset(connection, table_name, file_path)

        print("\nAll datasets loaded successfully!")

    except Exception as error:
        print("\nERROR:", error)
        raise

    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    main()
