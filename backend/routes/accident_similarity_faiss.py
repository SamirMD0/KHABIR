import numpy as np
import faiss
from ..database.models import db, AccidentCase

_index = None
_id_map = []

def build_index():
    global _index, _id_map

    cases = AccidentCase.query.filter(AccidentCase.embedding != None).all()
    if not cases:
        return None

    embeddings = [np.frombuffer(case.embedding, dtype=np.float32) for case in cases if case.embedding]
    _id_map = [case.id for case in cases if case.embedding]

    vectors = np.vstack(embeddings).astype(np.float32)

    dim = vectors.shape[1]
    _index = faiss.IndexFlatL2(dim)
    _index.add(vectors)

    return _index

def truncate_summary(text, max_len=200):
    if len(text) <= max_len:
        return text
    return text[:text.rfind(' ', 0, max_len)] + "..."

def get_similar_cases(case_id, k=3):
    global _index, _id_map

    case = AccidentCase.query.get(case_id)
    if not case or not case.embedding:
        return []

    query_vector = np.frombuffer(case.embedding, dtype=np.float32).reshape(1, -1)

    if _index is None or not _id_map:
        build_index()

    if _index is None or _index.ntotal == 0:
        return []

    distances, indices = _index.search(query_vector, k + 1)

    similar_cases = []
    for i, dist in zip(indices[0], distances[0]):
        if 0 <= i < len(_id_map) and _id_map[i] != case_id:
            sim_case = AccidentCase.query.get(_id_map[i])
            if sim_case:
                similar_cases.append({
                    "case_id": sim_case.id,
                    "summary": truncate_summary(sim_case.analysis_result or ""),
                    "score": round(1 / (1 + dist), 4)
                })
    return similar_cases
