# main.py

from fastapi import FastAPI
# from app.router.routes import router
from app.router.routes import router as register_router
from app.router.add_multiple_faces import router as multiple_faces_router
from app.router.members_list import router as members_list_router
from app.router.larawell_api import router as laravell_router
from app.router.laravell_face_detection import router as laravell_face_detection_router
# from app.database.database import engine
# from app.model.models import Base
from dotenv import load_dotenv
import os
from starlette.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# ✅ Load env file
load_dotenv()

# read all host

allowed_hosts = os.getenv("ALLOWED_HOSTS", "*").split(",")

# ✅ Add middleware
app.add_middleware(TrustedHostMiddleware, allowed_hosts=allowed_hosts)

# Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(members_list_router)
app.include_router(register_router)
app.include_router(multiple_faces_router)
app.include_router(laravell_router)
app.include_router(laravell_face_detection_router)