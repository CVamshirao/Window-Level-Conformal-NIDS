import pandas as pd

df = pd.read_parquet("data/processed/train_2018_primary.parquet", columns=["Destination Port", "Source Port", "norm_label"])
print(df.head(20))
print(df["Source Port"].describe())
print("Source Port unique count:", df["Source Port"].nunique())
print("Null count:", df["Source Port"].isnull().sum())

