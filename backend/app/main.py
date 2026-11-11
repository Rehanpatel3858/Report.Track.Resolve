import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, complaints, admin, officers, ai, help

app = FastAPI(
    title="Smart Grievance Management System",
    description="AI-Powered prototype for civic grievance management",
    version="1.0.0"
)

# Configure CORS for prototype
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for demo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(complaints.router, prefix="/api/complaints", tags=["Complaints"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
app.include_router(officers.router, prefix="/api/officers", tags=["Officers"])
app.include_router(ai.router, prefix="/api/ai", tags=["AI Routing"])
app.include_router(help.router, prefix="/api/help", tags=["Help Centre"])

@app.get("/api/departments")
def get_public_departments():
    from app.data.demo_data import get_departments
    return get_departments()

@app.get("/")
def read_root():
    return {"message": "Smart Grievance Management API is running."}
