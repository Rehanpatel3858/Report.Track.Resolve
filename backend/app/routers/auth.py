from fastapi import APIRouter, HTTPException, Depends, Header
from app.schemas.all_schemas import UserLogin, AdminLogin, User, Token
from app.data.demo_data import get_users
import os

router = APIRouter()

def get_current_user(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid token")
    token = authorization.split(" ")[1]
    
    if token == "admin-token":
        return User(id="admin", name="Admin", email="admin@example.com", role="ADMIN")
        
    users = get_users()
    for u in users:
        if u.id == token:
            return u
    raise HTTPException(status_code=401, detail="Invalid credentials")

def optional_current_user(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ")[1]
    
    if token == "admin-token":
        return User(id="admin", name="Admin", email="admin@example.com", role="ADMIN")
        
    users = get_users()
    for u in users:
        if u.id == token:
            return u
    return None

def get_current_admin(user: User = Depends(get_current_user)):
    if user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="Not authorized")
    return user

def get_current_officer(user: User = Depends(get_current_user)):
    if user.role != "OFFICER":
        raise HTTPException(status_code=403, detail="Not authorized")
    return user

def get_current_officer(user: User = Depends(get_current_user)):
    if user.role != "OFFICER":
        raise HTTPException(status_code=403, detail="Not authorized")
    return user

@router.post("/admin/login", response_model=Token)
def admin_login(login_data: AdminLogin):
    admin_user = os.getenv("ADMIN_USERNAME", "admin")
    admin_pass = os.getenv("ADMIN_PASSWORD", "admin123")
    
    if login_data.username == admin_user and login_data.password == admin_pass:
        return {"access_token": "admin-token", "token_type": "bearer"}
        
    raise HTTPException(status_code=401, detail="Invalid admin credentials")

@router.post("/citizen/login", response_model=Token)
def citizen_login(user: UserLogin):
    users = get_users()
    for u in users:
        # In demo, we just use a static password for everyone to keep it simple, or check a dummy one.
        if u.email == user.email and user.password == "password123":
            return {"access_token": u.id, "token_type": "bearer"}
            
    raise HTTPException(status_code=401, detail="Invalid credentials")

@router.post("/citizen/register", response_model=Token)
def citizen_register(user: UserLogin):
    users = get_users()
    # Check if exists
    for u in users:
        if u.email == user.email:
            raise HTTPException(status_code=400, detail="Email already registered")
            
    new_id = f"U{len(users) + 1}"
    new_user = User(id=new_id, name=user.email.split('@')[0], email=user.email, role="CITIZEN")
    users.append(new_user)
    
    return {"access_token": new_id, "token_type": "bearer"}

@router.get("/me", response_model=User)
def get_me(user: User = Depends(get_current_user)):
    return user
