# schema.py

from sqlalchemy import Column, Integer, String, TIMESTAMP
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.types import JSON

Base = declarative_base()

class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True)
    emp_no = Column(String, unique=True)
    photo = Column(String)
    embedding = Column(JSON)


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True)
    employee_id = Column(String)
    check_in = Column(TIMESTAMP)
    check_out = Column(TIMESTAMP)