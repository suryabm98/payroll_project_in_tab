# routes.py

from fastapi import APIRouter, UploadFile, File, Depends,Form
from sqlalchemy.orm import Session
from app.core.face_utils import extract_face_embedding as get_embedding, compare_faces
from datetime import datetime,timedelta
import numpy as np
import cv2
from app.database.database import get_db
from app.model.models import Employee, Attendance_device,Attendance_logs, DeviceType

from app.database.database import engine
print("✅ Connection DB URL:", engine.url)



router = APIRouter(prefix="/recognize-face", tags=["FastAPIFace_Detection"])


@router.post("/")
async def recognize_face(
                        file: UploadFile = File(...),
                        # name: str = "Unknown",                       
                        device_id: str = Form(...),   # ✅ accept device_id
                        db: Session = Depends(get_db)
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

    employees = db.query(Employee).all()
    print(f'INFO:(routes.py):Total Employees: {len(employees)}')

    best_match = None
    max_similarity = -1

    # 🔹 Compare embeddings
    for emp in employees:
        if not emp.embeddings:
            continue

        for emb in emp.embeddings:
            stored_embedding = np.array(emb)
            similarity = compare_faces(new_embedding, stored_embedding)

            if similarity > max_similarity:
                max_similarity = similarity
                best_match = emp
                print(f'INFO:(routes.py):New Best Match: {best_match.emp_no} with similarity {max_similarity:.4f}')

    # 🔹 Threshold check
    if max_similarity < 0.6 or best_match is None:
        return {
            "status": "failed", 
            "message": "Face not matched"
            }

    # 🔹 Auto Learning
    auto_learned = False
    if max_similarity > 0.7:
        emb_list = list(best_match.embeddings or [])

        is_duplicate = any(
            np.dot(new_embedding, np.array(e)) > 0.95 for e in emb_list
        )

        if not is_duplicate and len(emb_list) < 15:
            emb_list.append(new_embedding.tolist())
            best_match.embeddings = emb_list
            db.commit()
            auto_learned = True

    now = datetime.utcnow() + timedelta(hours=5, minutes=30)   # store UTC
    today = now.date()

    #  get device_type details(here we using name so we checked with name but we can also check with device code or id)
    device = db.query(Attendance_device).filter(Attendance_device.id == device_id).first()

    
    print(f'the devioce is :{device}')

    

    if not device:
        print(f'INFO:(routes.py):Device Lookup for "{device_id}": Not Found')
        print(f"❌ Invalid device: {device_id}")
        return {
            "status": "failed",
            "message": "Invalid device"
        }

    print(f'INFO:(routes.py):Device Lookup for "{device.name}": Found')

    device_type = db.query(DeviceType).filter(DeviceType.id == device.device_type_id).first()
    
    device_type_name = device_type.name if device_type else None

    # ✅ Get punch type from device
    mode = device.punch_type.upper()

    print(f"✅ Device: {device.name} | Type ID: {device.device_type_id} | Punch: {mode}")          

    # 🔹 Get last punch
    last_punch = db.query(Attendance_logs).filter(
                     Attendance_logs.employee_id == best_match.id
            ).order_by(Attendance_logs.date_time.desc()).first()
    
    print(f'INFO:(routes.py):Last Punch: {last_punch}')

    # ================= CHECK-IN =================
    if mode == "IN":
        if last_punch and last_punch.punch_type == "IN":
            diff = (now - last_punch.date_time).seconds
            if diff < 3:
                return {
                    "status": "success",
                    "employee_id": best_match.emp_no,
                    "message": "Already checked in recently"
                }


    # ================= CHECK-OUT =================
    elif mode == "OUT":
        if not last_punch or last_punch.punch_type == "OUT":
            return {
                "status": "failed",
                "message": "No active check-in"
            }

        diff = (now - last_punch.date_time).seconds
        if diff < 60:
            return {
                "status": "failed",
                "message": "Too soon to checkout"
            }

    new_attendance = Attendance_logs(
                                        employee_id=best_match.id,
                                        attendance_device_id=device.id, 
                                        date=today,
                                        date_time=now,
                                        punch_type=mode
                                    )
    print(f'INFO:(routes.py):New Attendance Record in OUT_CAMERA: {new_attendance.employee_id}, \n{new_attendance.attendance_device_id}, \n{new_attendance.date}, \n{new_attendance.date_time}, \n{new_attendance.punch_type}')

    db.add(new_attendance)
    db.commit()

    return {
            "status": "success",
            "employee_id": best_match.emp_no,
            "date_time": str(now),
            "punch_type": mode,
            "device" : device.name,
            "device_type": device_type_name,            
            "auto_learned": auto_learned,
            "total_samples": len(best_match.embeddings)
        }


 # 30-04-2026(Thursday) 11:30 PM code was comment because of changing new logic

# from fastapi import APIRouter, UploadFile, File, Depends
# from sqlalchemy.orm import Session
# from app.core.face_utils import extract_face_embedding as get_embedding, compare_faces
# from datetime import datetime
# import numpy as np
# import cv2
# from app.database.database import get_db
# from app.model.models import Employee, Attendance


# # TAG NAME: Face_Detection
# router = APIRouter(prefix="/recognize-face", tags=["Face_Detection"])

# @router.post("/")
# async def recognize_face(
#     file: UploadFile = File(...),
#     mode: str = "in",
#     device_id: str = "TAB1",
#     db: Session = Depends(get_db)
# ):

#     contents = await file.read()
#     np_arr = np.frombuffer(contents, np.uint8)
#     frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

#     new_embedding = get_embedding(frame)

#     if new_embedding is None:
#         return {"status": "failed", "message": "No face detected"}

#     employees = db.query(Employee).all()

#     best_match = None
#     max_similarity = -1

#     # 🔹 Compare embeddings
#     for emp in employees:
#         if not emp.embeddings:
#             continue

#         for emb in emp.embeddings:
#             stored_embedding = np.array(emb)
#             similarity = compare_faces(new_embedding, stored_embedding)

#             if similarity > max_similarity:
#                 max_similarity = similarity
#                 best_match = emp

#     # 🔹 Threshold check
#     if max_similarity < 0.6 or best_match is None:
#         return {"status": "failed", "message": "Face not matched"}

#     # 🔹 Auto Learning
#     auto_learned = False
#     if max_similarity > 0.7:
#         emb_list = list(best_match.embeddings or [])

#         is_duplicate = any(
#             np.dot(new_embedding, np.array(e)) > 0.95 for e in emb_list
#         )

#         if not is_duplicate and len(emb_list) < 15:
#             emb_list.append(new_embedding.tolist())
#             best_match.embeddings = emb_list
#             db.commit()
#             auto_learned = True

#     now = datetime.now()

#     # 🔹 LAST IN
#     last_in = db.query(Attendance).filter(
#         Attendance.employee_id == best_match.id,
#         Attendance.check_in != None
#     ).order_by(Attendance.id.desc()).first()

#     # 🔹 LAST OUT
#     last_out = db.query(Attendance).filter(
#         Attendance.employee_id == best_match.id,
#         Attendance.check_out != None
#     ).order_by(Attendance.id.desc()).first()

#     last_check_in = last_in.check_in if last_in else None
#     last_check_out = last_out.check_out if last_out else None

#     # ================= CHECK-IN =================
#     if mode == "in":

#         if last_in:
#             diff = (now - last_in.check_in).seconds
#             if diff < 3:
#                 return {
#                     "status": "success",
#                     "employee_id": best_match.emp_no,
#                     "message": "Already checked in recently"
#                 }

#         new_attendance = Attendance(
#             employee_id=best_match.id,
#             check_in=now,
#             device_id=device_id,
#             mode="in"
#         )

#         db.add(new_attendance)
#         db.commit()

#         return {
#             "status": "success",
#             "employee_id": best_match.emp_no,
#             "current_check_in": str(now),
#             "last_check_out": str(last_check_out) if last_check_out else None,
#             "mode": "in",
#             "auto_learned": auto_learned,
#             "total_samples": len(best_match.embeddings),
#         }

#     # ================= CHECK-OUT =================
#     elif mode == "out":

#         last_attendance = db.query(Attendance).filter(
#             Attendance.employee_id == best_match.id,
#             Attendance.check_out == None
#         ).order_by(Attendance.id.desc()).first()

#         if not last_attendance:
#             return {"status": "failed", "message": "No active check-in"}

#         diff = (now - last_attendance.check_in).seconds
#         if diff < 60:
#             return {"status": "failed", "message": "Too soon to checkout"}

#         last_attendance.check_out = now
#         last_attendance.device_id = device_id
#         last_attendance.mode = "out"

#         db.commit()

#         return {
#             "status": "success",
#             "employee_id": best_match.emp_no,
#             "current_check_out": str(now),
#             "last_check_in": str(last_check_in) if last_check_in else None,
#             "mode": "out",
#             "auto_learned": auto_learned,
#             "total_samples": len(best_match.embeddings)
#         }
        
