from qdrant_client import QdrantClient

from .config import Settings
from .rag import embeddings, index

if __name__ == "__main__":
    s = Settings()
    index(s, QdrantClient(url=s.qdrant_url), embeddings(s))
    print("ingest complete")
