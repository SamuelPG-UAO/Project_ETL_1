import os
import pandas as pd

def load_data(tables, use_postgres=False):

    print("\n=== LOADING DATA ===")

    # -------------------------
    # Guardar siempre en CSV
    # -------------------------
    output_path = "data/processed"

    os.makedirs(output_path, exist_ok=True)

    for name, df in tables.items():

        file_path = os.path.join(output_path, f"{name}.csv")

        df.to_csv(file_path, index=False)

        print(f"Saved CSV: {file_path}")

    # -------------------------
    # Intentar cargar a PostgreSQL
    # -------------------------
    if use_postgres:

        try:

            from sqlalchemy import create_engine

            engine = create_engine(
                "postgresql+psycopg2://postgres:1234567890@localhost:5432/ods_pobreza"
            )

            for name, df in tables.items():

                df.to_sql(
                    name,
                    engine,
                    if_exists="replace",
                    index=False
                )

                print(f"Loaded to PostgreSQL table: {name}")

            print("\nPostgreSQL load completed")

        except Exception as e:

            print("\n⚠ PostgreSQL not available")
            print("Only CSV files were generated")
            print("Error:", e)

    print("\n=== LOAD FINISHED ===")