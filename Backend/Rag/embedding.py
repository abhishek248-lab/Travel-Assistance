import chunking
from sentence_transformers import SentenceTransformer

def embedding_doc(chunks, model_name = "all-MiniLM-L6-v2"):
        model = SentenceTransformer(model_name)
        texts = [chunk.page_content for chunk in chunks]
        embeddings = model.encode(texts,show_progress_bar = True)

        return embeddings

embeddings = embedding_doc(chunking.chunks)
