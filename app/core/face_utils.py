# face_utils.py (InsightFace Version)

import numpy as np
from insightface.app import FaceAnalysis

# Initialize model (loads detection + recognition)
app = FaceAnalysis(name="buffalo_l")  # best model
app.prepare(ctx_id=0)  # 0 = CPU, use -1 if error


def extract_face_embedding(image):
    faces = app.get(image)
    if not faces:
        return None    
    face = max(faces, key=lambda x: (x.bbox[2]-x.bbox[0]) * (x.bbox[3]-x.bbox[1]))
    embedding = face.embedding

    # Normalize (important)
    embedding = embedding / np.linalg.norm(embedding)

    return embedding


def compare_faces(emb1, emb2):
    similarity = np.dot(emb1, emb2)
    return similarity