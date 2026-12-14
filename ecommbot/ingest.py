from ecommbot.data_converter import dataconverter
from dotenv import load_dotenv
import os
import pandas as pd
from langchain_openai import OpenAIEmbeddings
from langchain_astradb.vectorstores import AstraDBVectorStore

load_dotenv()

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
ASTRA_DB_API_ENDPOINT = os.getenv("ASTRA_DB_API_ENDPOINT")
ASTRA_DB_APPLICATION_TOKEN = os.getenv("ASTRA_DB_APPLICATION_TOKEN")
# ASTRA_DB_KEYSPACE = os.getenv("ASTRA_DB_KEYSPACE")


embedding  = OpenAIEmbeddings(model="embeddinggemma-2",
                              base_url = "https://api.sarvam.ai/v2",
                              api_key=os.environ["SARVAM_API_KEY"],
                              check_embedding_ctx_length= False)

def ingestdata(status):
    vstore = AstraDBVectorStore(
        embedding= embedding,
        collection_name= "ecommerce_chatbot",
        api_endpoint= ASTRA_DB_API_ENDPOINT,
        token = ASTRA_DB_APPLICATION_TOKEN,
        # namespace=ASTRA_DB_API_ENDPOINT
    )

    storage = status

    if storage ==None:
        docs = dataconverter()
        inserted_ids = vstore.add_documents(docs)
    else:
        return vstore
    return vstore,inserted_ids


if __name__== "__main__":
    vstore,inserted_ids = ingestdata(None)
    print(f"\n Inserted{len(inserted_ids)}documents")
    results = vstore.similarity_search("can you tell me about the low budget air and temperature measuring sensors?")
    for res in results:
        print(f"*{res.page_content}[{res.metadata}]")


