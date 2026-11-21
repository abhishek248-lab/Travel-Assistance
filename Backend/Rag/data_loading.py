import os
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_core.documents import Document
from pathlib import Path
import easyocr

#data ingestion
def load_documents(path):
    documents=list()
    files = Path(path).glob("*")

    for file in files:
        if file.suffix == '.pdf':
            loaders = PyMuPDFLoader(file)
            documents.extend(loaders.load())

        elif file.suffix in [".jpeg",".jpg",".png"]:
            reader = easyocr.Reader(['en'])
            text = reader.readtext(str(file), detail=0)
            doc = Document(
                page_content=" ".join(text),
                metadata ={"source":str(file)}
            )
            documents.append(doc)
        else:
            print(f"unsupported file: {file.name}")

    return documents

doc = load_documents(r'C:\Users\ABHISHEK\Documents\Travel-Assistance\Backend\Rag\Documents')
