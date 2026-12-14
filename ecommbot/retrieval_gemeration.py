from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_sarvam import ChatSarvam
from ecommbot.ingest import ingestdata
from langchain_core.vectorstores import VectorStore

def generation(vstore):

    retriever = vstore.as_retriever(search_kwargs = {"k":3})

    PRODUCT_BOT_TEMPLATE = """
        your ecommercebot bot is an expert oin product recommandations and costumer queries
        it analyzes product titles, price, reviews and other information to provide accurate and helpful responses.
        Ensure your answers are relevant to the product context and refrain from straying off-topic.
        Additionally also provide URL for the ease of user.
        Your responses should be concise and informative. You can give responses in the same langauge as user askes 
        CONTEXT:{context}
        QUESTION: {question}
        YOUR ANSWER:
        """

    prompt = ChatPromptTemplate.from_template(PRODUCT_BOT_TEMPLATE)

    llm =  ChatSarvam()

    chain = (
        {"context":retriever , "question" : RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    return chain


if __name__ == "__main__":
    vstore = ingestdata("done")
    chain = generation(vstore)
    print(chain.invoke(""))
    