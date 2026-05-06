from fastapi import APIRouter, UploadFile, File, Form
import numpy as np
from app.core.face_utils import extract_face_embedding as get_embedding, compare_faces
import cv2
import json

router = APIRouter(prefix="/updated_recognize-face", tags=["laravell_Face_Detection"])


@router.post("/")
async def recognize_face(
    file: UploadFile = File(...),
    employees: str = Form(...),
    # device_id: str = Form(...)   # ✅ accept device_id
):

    contents = await file.read()
    np_arr = np.frombuffer(contents, np.uint8)
    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    new_embedding = get_embedding(frame)

    if new_embedding is None:
        return {
            "status": "failed",
            "message": "No face detected"
        }

    employees = json.loads(employees)

    best_match = None
    max_similarity = -1

    for emp in employees:

        if not emp.get("embeddings"):
            continue

        for emb in emp["embeddings"]:

            # ✅ Case 1: already list
            if isinstance(emb, list):
                clean_emb = emb

            # ✅ Case 2: string → convert safely
            elif isinstance(emb, str):
                try:
                    clean_emb = json.loads(emb)
                except:
                    print("❌ Invalid embedding string:", emb)
                    continue
            else:
                continue

            # ✅ Convert to numpy safely
            try:
                stored_embedding = np.array(clean_emb, dtype=np.float32)
            except Exception as e:
                print("❌ Conversion error:", e)
                continue

            similarity = compare_faces(new_embedding, stored_embedding)

            if similarity > max_similarity:
                max_similarity = similarity
                best_match = emp
                print(f'INFO:(routes.py):New Best Match: {best_match.get("emp_no")} with similarity {max_similarity:.4f}')

    #  Not matched
    if max_similarity < 0.6 or best_match is None:
        return {
            "status": "failed",
            "message": "Face not matched"
        }
    

    auto_learned = False

    if max_similarity > 0.7:
        emb_list = list(best_match.get("embeddings") or [])

    # Convert all embeddings to numpy for comparison
        is_duplicate = False
        for e in emb_list:
            try:
                if isinstance(e, str):
                    e = json.loads(e)
                e = np.array(e, dtype=np.float32)

                if np.dot(new_embedding, e) > 0.95:
                    is_duplicate = True
                    break
            except:
                continue

    # Add new embedding if not duplicate
        if not is_duplicate and len(emb_list) < 15:
            emb_list.append(new_embedding.tolist())

            # update inside response object only (NOT DB)
            best_match["embeddings"] = emb_list
            auto_learned = True   # 🔥 important

            
    return {
        "status": "success",
        "employee_id": best_match["id"],
        "confidence": float(max_similarity),
        "auto_learned": auto_learned,
        "updated_embeddings": best_match["embeddings"] if auto_learned else None
    }