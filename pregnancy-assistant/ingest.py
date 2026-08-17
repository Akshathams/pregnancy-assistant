import os
import pandas as pd
from minsearch import Index

DATA_PATH = os.getenv("DATA_PATH", "data/data.csv")

def load_index(data_path=DATA_PATH):
    df = pd.read_csv(data_path)
    documents = df.to_dict(orient="records")

    index = Index(
    text_fields=[
        "trimester",
        "category",
        "question",
        "answer",
        "warning_signs",
        "keywords",
    ],
    keyword_fields=["id"]
)

    index.fit(documents)
    return index