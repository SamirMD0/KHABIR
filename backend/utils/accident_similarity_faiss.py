import os
import pickle
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from backend.database.models import db, AccidentCase

# Load sentence transformer model
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Load embeddings from DB
cases = AccidentCase.query.filter(AccidentCase.embedding != None).all()
embeddings = []
metadata = []

for case in cases:
    vec = pickle.loads(case.embedding)
    embeddings.append(vec)
    metadata.append({
        "id": case.id,
        "vehicle_type": case.vehicle_type,
        "vehicle_color": case.vehicle_color,
        "damage_details": case.damage_details,
        "analysis_result": case.analysis_result
    })

if not embeddings:
    raise ValueError("No embeddings found in the database.")

# Convert to NumPy array
embedding_matrix = np.array(embeddings).astype(np.float32)

# Create FAISS index
index = faiss.IndexFlatL2(embedding_matrix.shape[1])
index.add(embedding_matrix)

# Save index and metadata
faiss.write_index(index, "faiss_index.idx")
with open("faiss_metadata.pkl", "wb") as f:
    pickle.dump(metadata, f)

print(f"Indexed {len(metadata)} accident cases.")
