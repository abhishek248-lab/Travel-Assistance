import embedding,chunking
import chromadb


def store_embeddings(path,embeddings):
        
        texts = [chunk.page_content for chunk in chunking.chunks]
        metadata = [chunk.metadata for chunk in chunking.chunks]

        client = chromadb.PersistentClient(path=path)
        collection = client.get_or_create_collection(
                name = "saferoute_doc"
        )
        collection.add(
            ids=[f"id{i}" for i in range(len(texts))],
            documents=texts, 
            metadatas=metadata,
            embeddings=embeddings
        )

store_embeddings(r"C:\Users\ABHISHEK\Documents\Travel-Assistance\Backend\Rag\vector_database",embedding.embeddings)


