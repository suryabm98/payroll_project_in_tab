from sqlalchemy import Column,Integer,String,TIMESTAMP,Date, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.types import JSON
from sqlalchemy.dialects.mysql import CHAR
import uuid
from datetime import datetime
from sqlalchemy import ForeignKey

Base = declarative_base()

class Employee(Base):
    __tablename__ = "employee"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    emp_no = Column(String(50), unique=True)
    photo = Column(String(255))
    embeddings = Column(JSON)

class DeviceType(Base):
    __tablename__ = "device_type"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(50), nullable=False)

class Attendance_device(Base):
    __tablename__ = "attendance_device"
    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(50), nullable=False)
    device_code = Column(String(50), unique=True, nullable=False)
    device_type_id = Column(CHAR(36), ForeignKey("device_type.id"), nullable=False)
    punch_type = Column(String(10), nullable=False)   # IN / OUT / IN-OUT
    location = Column(String(100), nullable=True)


class Attendance_logs(Base):
    __tablename__ = "attendance_log"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = Column(CHAR(36), ForeignKey("employee.id"))  # ✅ FIX
    attendance_device_id = Column(CHAR(36), ForeignKey("attendance_device.id"))
    date = Column(Date)
    date_time = Column("date_time", DateTime, default=datetime.utcnow)
    punch_type = Column(String(50))   # IN/out


