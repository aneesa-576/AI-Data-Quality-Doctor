import pandas as pd


def profile_dataset(df):
    profile = {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": df.columns.tolist(),
        "data_types": {},
        "missing_values": {},
        "unique_values": {},
        "duplicate_rows": int(df.duplicated().sum()),
        "numerical_columns": [],
        "categorical_columns": []
    }

    for column in df.columns:
        profile["data_types"][column] = str(df[column].dtype)
        profile["missing_values"][column] = int(df[column].isnull().sum())
        profile["unique_values"][column] = int(df[column].nunique())

    profile["numerical_columns"] = (
        df.select_dtypes(include="number").columns.tolist()
    )

    profile["categorical_columns"] = (
        df.select_dtypes(exclude="number").columns.tolist()
    )

    return profile