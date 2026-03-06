import pandas as pd

def extract_data():

    print("Extracting data...")

    df = pd.read_csv(
        "data/raw/personas(departamental)2023-CEP.csv",
        encoding="latin1"
    )

    print("Data extracted successfully")

    return df