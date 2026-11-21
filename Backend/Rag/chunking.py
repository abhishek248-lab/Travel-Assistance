import data_loading
from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_document(documents,chunk_size=500,chunk_overlap=80):
    """split document into smaller chunks for better rag performance"""

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n","\n"," ",""]
    )
    chunk_docs = text_splitter.split_documents(documents)
    return chunk_docs

chunks = split_document(data_ingestion.doc) 

