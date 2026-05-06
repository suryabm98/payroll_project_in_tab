# members_list.py

from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.model.models import Employee

router = APIRouter(prefix = "/List", tags = ["Members_List API"])


@router.get("/")

def get_members_list(db: Session = Depends(get_db)):
    members = db.query(Employee).all()
    return members

@router.get("/{emp_no}")
def get_member(emp_no: str, db: Session = Depends(get_db)):
    member = db.query(Employee).filter(Employee.emp_no == emp_no).first()
    print(f'no member found with ID: {member}')
    if member:
        return member
    else:
        return {
               "message": "Member not found"
               }