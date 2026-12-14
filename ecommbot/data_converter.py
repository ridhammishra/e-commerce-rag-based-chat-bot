import os 
from pathlib import Path
import pandas as pd
from langchain_core.documents import Document


def dataconverter():
    data_url = "./data/chatbot_products.csv"
    candidate_paths = [
        Path(data_url),
        Path.cwd().parent / "data" / "chatbot_products.csv",
    ]

    data_url = next((str(path.resolve()) for path in candidate_paths if path.exists()), None)

    if data_url is None:
        raise FileNotFoundError("Could not find data/chatbot_products.csv")

    data = pd.read_csv(data_url)
    data = data[["Platform", "Title", "Price", "Top Reviews", "URL"]]
    product_list = []

    for index, row in data.iterrows():
        obj = {
            'product_name': row['Title'],
            'review': row["Top Reviews"],
            'platform':row["Platform"],
            'URL': row["URL"],
            'Price': row["Price"]
        }

        product_list.append(obj)

    from langchain_core.documents import Document

    docs = []

    for entry in product_list:
        metadata = {"platform": entry["platform"],
                    "URL" : entry["URL"],
                    "price":entry["Price"]}
        doc = Document(page_content= f"Product: {entry["product_name"]}\nTop Reviews: {entry["review"]}" , metadata = metadata)
        docs.append(doc)

    return docs