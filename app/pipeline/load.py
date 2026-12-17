import json
import uuid
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.http.models import PointStruct, Distance, VectorParams, PayloadSchemaType
from app.core.config import settings

embedding_model = SentenceTransformer("nomic-ai/nomic-embed-text-v1")
qdrant_client = QdrantClient(url=settings.qdrant_url)

COLLECTION_NAME = "ecommerce_products"

def setup_qdrant():
    if not qdrant_client.collection_exists(COLLECTION_NAME):
        qdrant_client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=768,  # Size of the embedding vector
                distance=Distance.COSINE  # Use cosine distance for similarity search
            )
        )
        print(f"Collection '{COLLECTION_NAME}' created.")
        
        qdrant_client.create_payload_index(collection_name=COLLECTION_NAME, field_name="price", field_schema=PayloadSchemaType.FLOAT)
        qdrant_client.create_payload_index(collection_name=COLLECTION_NAME, field_name="category", field_schema=PayloadSchemaType.KEYWORD)
        print(f"Payload indexes for 'price' and 'category' created.")
        
def embed_and_load_chunks(input_file: str, batch_size: int = 100):
    with open(input_file, "r", encoding="utf-8") as f:
        points = []
        for line in f:
            doc = json.loads(line)
            content = doc.get("content", "")
            metadata = doc.get("metadata", {})
            parent_doc_id = doc.get("parent_doc_id", "")
            chunk_id = doc.get("chunk_id", str(uuid.uuid4()))
            
            # Create embedding vectors
            embedding = embedding_model.encode(content)
            embedding_vector = embedding.tolist()  
            
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, chunk_id))
            point = PointStruct(
                id=point_id,
                vector=embedding_vector,
                payload={
                    "parent_doc_id": parent_doc_id,
                    "chunk_id": chunk_id,
                    "content": content,
                    "category": metadata.get("category"),
                    "price": metadata.get("price"),
                    "typed": metadata.get("typed")
                }
            )
            points.append(point)
            if len(points) > batch_size:
                qdrant_client.upsert(
                    collection_name=COLLECTION_NAME,
                    points=points
                )
                points = []
                
        if points:
            qdrant_client.upsert(
                collection_name=COLLECTION_NAME,
                points=points
            )
    print(f"Loaded {len(points)} chunks into Qdrant.")
    
if __name__ == "__main__":
    setup_qdrant()
    input_file="/app/data/products_data_chunks.jsonl"
    print("Starting embedding and loading process...")
    embed_and_load_chunks(input_file)
    print("Embedding and loading process completed.")