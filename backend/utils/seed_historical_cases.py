import os
import csv
import numpy as np
import pickle
import faiss
from flask import Flask
from sentence_transformers import SentenceTransformer
from backend.database.models import db, AccidentCase

# --- App + DB Setup ---
app = Flask(__name__)

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
db_path = os.path.join(base_dir, "database", "accident.db")
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# --- Paths ---
CSV_PATH = os.path.join(base_dir, "backend", "data", "accident_summaries.csv")
FAISS_INDEX_PATH = os.path.join(base_dir, "faiss", "accident_index.index")
FAISS_MAPPING_PATH = os.path.join(base_dir, "faiss", "accident_mapping.pkl")

# --- Model ---
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# --- Run Seeding Logic ---
with app.app_context():
    # Step 1: Insert summaries as "historical" cases
    with open(CSV_PATH, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        count = 0
        for row in reader:
            summary = row["summary"].strip()
            embedding = embedding_model.encode([summary])[0].astype(np.float32).tobytes()
            case = AccidentCase(
                analysis_result=summary,
                embedding=embedding,
                status="historical"
            )
            db.session.add(case)
            count += 1
        db.session.commit()
        print(f"✅ Seeded {count} historical cases from CSV.")

    # Step 2: Build FAISS index from historical cases
    historical_cases = AccidentCase.query.filter(
        AccidentCase.status == "historical",
        AccidentCase.embedding != None
    ).all()

    if not historical_cases:
        print("⚠️ No historical cases found with embeddings.")
        exit()

    vectors = np.vstack([
        np.frombuffer(case.embedding, dtype=np.float32)
        for case in historical_cases
    ]).astype(np.float32)

    index = faiss.IndexFlatL2(vectors.shape[1])
    index.add(vectors)

    mapping = {i: case.id for i, case in enumerate(historical_cases)}

    os.makedirs(os.path.join(base_dir, "faiss"), exist_ok=True)
    faiss.write_index(index, FAISS_INDEX_PATH)
    with open(FAISS_MAPPING_PATH, "wb") as f:
        pickle.dump(mapping, f)

    print(f"📦 FAISS index built with {len(historical_cases)} vectors.")
