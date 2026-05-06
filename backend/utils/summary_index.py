import os
import csv
import faiss
import numpy as np
import pickle
from sentence_transformers import SentenceTransformer

# === Paths ===
CSV_PATH = os.path.join("backend", "data", "accident_summaries.csv")
FAISS_INDEX_PATH = os.path.join("backend", "data", "summary_index.faiss")
SUMMARY_MAPPING_PATH = os.path.join("backend", "data", "summary_mapping.pkl")

# === Model ===
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# === In-memory cache ===
summary_index = None
summary_mapping = []


def build_summary_index():
    global summary_index, summary_mapping

    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError("accident_summaries.csv not found.")

    summaries = []
    summary_mapping = []

    with open(CSV_PATH, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for i, row in enumerate(reader):
            summary = row.get("summary")
            if summary:
                summaries.append(summary.strip())
                summary_mapping.append(summary.strip())

    # Generate embeddings
    embeddings = embedding_model.encode(summaries, convert_to_numpy=True).astype(np.float32)

    # Build FAISS index
    dim = embeddings.shape[1]
    summary_index = faiss.IndexFlatL2(dim)
    summary_index.add(embeddings)

    # Save index and mapping
    faiss.write_index(summary_index, FAISS_INDEX_PATH)
    with open(SUMMARY_MAPPING_PATH, "wb") as f:
        pickle.dump(summary_mapping, f)

    print("✅ Summary index built and saved.")


def load_summary_index():
    global summary_index, summary_mapping

    if os.path.exists(FAISS_INDEX_PATH) and os.path.exists(SUMMARY_MAPPING_PATH):
        summary_index = faiss.read_index(FAISS_INDEX_PATH)
        with open(SUMMARY_MAPPING_PATH, "rb") as f:
            summary_mapping = pickle.load(f)
    else:
        build_summary_index()


def search_similar_summary(query, top_k=3):
    global summary_index, summary_mapping

    if summary_index is None:
        load_summary_index()

    query_embedding = embedding_model.encode([query], convert_to_numpy=True).astype(np.float32)
    distances, indices = summary_index.search(query_embedding, top_k)

    results = []
    for i, dist in zip(indices[0], distances[0]):
        if i < len(summary_mapping):
            results.append({
                "summary": summary_mapping[i],
                "score": round(1 / (1 + dist), 3)  # similarity from L2
            })

    return results
