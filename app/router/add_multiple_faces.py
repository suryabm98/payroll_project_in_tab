# multiple faces.py

from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session
from app.core.face_utils import extract_face_embedding as get_embedding
from app.model.models import Employee
import numpy as np
from app.database.database import get_db
import cv2

router = APIRouter(prefix="/add-more-faces", tags=["Add more face"])



@router.post("/")
async def add_sample(
                    emp_no: str,
                    file: UploadFile = File(...),
                    db: Session = Depends(get_db)
                ):

    # 🔹 1. Check employee exists
    emp = db.query(Employee).filter(Employee.emp_no == emp_no).first()

    if not emp:
        return {
            "status": "failed",
            "message": "Employee not found"
        }

    #  Read image
    contents = await file.read()
    np_arr = np.frombuffer(contents, np.uint8)
    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    # Get embedding
    embedding = get_embedding(frame)

    if embedding is None:
        return {
            "status": "failed",
            "message": "No face detected"
        }

    #  Initialize embeddings if empty
    if not emp.embeddings:
        emp.embeddings = []

    # Initialize if empty
    emb_list = list(emp.embeddings) if emp.embeddings else []

    #  Limit to max 10 samples (best practice)
    if len(emb_list) >= 10:
        return {
            "status": "failed",
            "message": "Maximum 10 samples already added"
        }

    #  Add new embedding
    emb_list.append(embedding.tolist())
    
    # Reassign (IMPORTANT)
    emp.embeddings = emb_list.copy()  #  IMPORTANT
   
    #  7. Save
    db.commit()
    db.refresh(emp)
    

    return {
        "status": "success",
        "message": "New face samples added successfully",
        "total_samples": len(emp.embeddings)
    }