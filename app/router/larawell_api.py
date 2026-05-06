# larawell_api.py

from fastapi import APIRouter, UploadFile, File, Form, Depends
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.model.models import Employee
from app.core.face_utils import extract_face_embedding as get_embedding
import numpy as np
import cv2
import os
import uuid
import requests

router = APIRouter(prefix="/register_photo", tags=["Face_Register_in laravell"])

UPLOAD_API = "http://10.198.183.224:8000/api/UploadImage"
# UPLOAD_API = "https://payroll.do365tech.com/uploads/"


@router.post("/")
async def register_employee(
    id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    
    employee = db.query(Employee).filter(Employee.id == id).first()

    if not employee:
        return {
            "status": "failed",
            "message": "Employee not found"
        }
    
    # 📸 Read image
    contents = await file.read()
    np_arr = np.frombuffer(contents, np.uint8)
    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    # Generate embedding
    embedding = get_embedding(frame)

    if embedding is None:
        return {
                "status": "failed", 
                "message": "Face not detected"
                }

    # =========================================
    # ✅ Upload Image to Laravel Server
    # =========================================

    try:
        files = {
            "file" : (file.filename, contents,file.content_type)
        }
        response = requests.post(UPLOAD_API, files=files)

        if response.status_code !=200:
            return {
                "status" : "failed",
                "message" : "Image upload failed"
            }

        data = response.json()
        image_url = data.get("file_url")  # expected from Laravel

        if not image_url:
            return {
                "status" : "failed",
                "message" : "Invalid response from upload server"
            }
    except Exception as e:
        return {
            "status" : "failed",
            "message" : f"Error uploading image: {str(e)}"
        }
    
    # update photo and embeding

    employee.photo = image_url
    employee.embeddings = [embedding.tolist()]  # # JSON format

    db.commit()              # MUST
    db.refresh(employee)     # optional but good


    return {
        "status": "success",
        "message": "Photo uploaded successfully",
        "id": id,
        "image_url" : image_url
    }





# from fastapi import APIRouter, UploadFile, File, Form, Depends
# from sqlalchemy.orm import Session
# from app.database.database import get_db
# from app.model.models import Employee
# from app.core.face_utils import extract_face_embedding as get_embedding
# import numpy as np
# import cv2
# import os
# import uuid
# import requests

# router = APIRouter(prefix="/register_photo", tags=["Face_Register_in laravell"])

# UPLOAD_DIR = "uploads"
# os.makedirs(UPLOAD_DIR, exist_ok=True)


# @router.post("/")
# async def register_employee(
#     id: str = Form(...),
#     file: UploadFile = File(...),
#     db: Session = Depends(get_db)
# ):
    
#     employee = db.query(Employee).filter(Employee.id == id).first()

#     if not employee:
#         return {
#             "status": "failed",
#             "message": "Employee not found"
#         }
    
#     # 📸 Read image
#     contents = await file.read()
#     np_arr = np.frombuffer(contents, np.uint8)
#     frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

#     # Generate embedding
#     embedding = get_embedding(frame)

#     if embedding is None:
#         return {
#                 "status": "failed", 
#                 "message": "Face not detected"
#                 }

#     # Save image (optional but useful)
#     file_name = f"{id}_{uuid.uuid4().hex}.jpg"
#     file_path = os.path.join(UPLOAD_DIR, file_name)

#     with open(file_path, "wb") as f:
#         f.write(contents)

#     # update photo and embeding

#     employee.photo = file_path
#     employee.embeddings = [embedding.tolist()]  # # JSON format

#     db.commit()              # MUST
#     db.refresh(employee)     # optional but good


#     return {
#         "status": "success",
#         "message": "Photo and embedding updated successfully",
#         "id": id
#     }