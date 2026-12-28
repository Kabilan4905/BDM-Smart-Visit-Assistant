import pandas as pd
import os

DATA_PATH = "data"

files = [
    "outlets.csv",
    "billing-monthly.csv",
    "visit-log.csv",
    "bdms.csv"
]

for file in files:

    path = os.path.join(DATA_PATH, file)

    df = pd.read_csv(path)

    print("\n" + "=" * 70)
    print("FILE:", file)
    print("=" * 70)

    print("\nShape:", df.shape)

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nFirst 5 rows:")
    print(df.head().to_string())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:", df.duplicated().sum())