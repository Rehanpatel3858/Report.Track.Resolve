from fastapi import APIRouter, HTTPException, Depends, Header, status
from typing import Dict, Any
from app.schemas.all_schemas import (
    UserLogin, CitizenRegister, OfficerLogin, AdminLogin, User, Token
)
from app.db.mysql import (
    get_user_by_id_or_code,
    find_user_for_login,
    create_citizen_user,
)
from app.services.auth_service import (
    hash_password, verify_password, create_access_token, decode_access_token
)

router = APIRouter()


def _user_public_dict(u: User) -> Dict[str, Any]:
    return {
        "id": u.id,
        "mysql_id": u.mysql_id,
        "name": u.name,
        "email": u.email,
        "phone": u.phone,
        "role": u.role.lower(),
        "department_id": u.department_id,
    }


def get_current_user(authorization: str = Header(None)) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")
    token = authorization.split(" ", 1)[1].strip()
    if not token or token in ("null", "undefined"):
        raise HTTPException(status_code=401, detail="Authentication required")

    payload = decode_access_token(token)
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token subject")

    user = get_user_by_id_or_code(str(user_id))
    if not user:
        raise HTTPException(status_code=401, detail="User account not found")
    return user


def optional_current_user(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ", 1)[1].strip()
    if not token or token in ("null", "undefined"):
        return None
    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if not user_id:
            return None
        return get_user_by_id_or_code(str(user_id))
    except HTTPException:
        return None


def get_current_admin(user: User = Depends(get_current_user)) -> User:
    if user.role.upper() != "ADMIN":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return user


def get_current_officer(user: User = Depends(get_current_user)) -> User:
    if user.role.upper() != "OFFICER":
        raise HTTPException(status_code=403, detail="Officer privileges required")
    return user


def get_current_citizen(user: User = Depends(get_current_user)) -> User:
    if user.role.upper() != "CITIZEN":
        raise HTTPException(status_code=403, detail="Citizen privileges required")
    return user


@router.post("/admin/login", response_model=Token)
def admin_login(login_data: AdminLogin):
    identifier = (login_data.username or login_data.email or "").strip()
    if not identifier or not login_data.password:
        raise HTTPException(status_code=400, detail="Username/email and password are required")

    admin_user = find_user_for_login(identifier, "admin")
    if not admin_user or not verify_password(login_data.password, admin_user.password_hash or ""):
        raise HTTPException(status_code=401, detail="Invalid admin credentials")

    token = create_access_token(
        subject=admin_user.id,
        role="admin",
        email=admin_user.email,
        name=admin_user.name,
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": "admin",
        "user": _user_public_dict(admin_user),
    }


@router.post("/officer/login", response_model=Token)
def officer_login(login_data: OfficerLogin):
    identifier = (login_data.identifier or login_data.email or "").strip()
    if not identifier or not login_data.password:
        raise HTTPException(status_code=400, detail="Officer ID/email and password are required")

    officer = find_user_for_login(identifier, "officer")
    if not officer or not verify_password(login_data.password, officer.password_hash or ""):
        raise HTTPException(status_code=401, detail="Invalid officer ID/email or password")

    token = create_access_token(
        subject=officer.id,
        role="officer",
        email=officer.email,
        name=officer.name,
        department_id=officer.department_id,
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": "officer",
        "user": _user_public_dict(officer),
    }


@router.post("/citizen/register", status_code=status.HTTP_201_CREATED)
def citizen_register(payload: CitizenRegister):
    name = payload.name.strip()
    raw_identifier = (payload.identifier or payload.email or payload.phone or "").strip()
    if not name:
        raise HTTPException(status_code=400, detail="Full name is required")
    if not raw_identifier:
        raise HTTPException(status_code=400, detail="Email or phone number is required")
    if len(payload.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters long")

    is_email = "@" in raw_identifier
    email_val = (payload.email or (raw_identifier if is_email else "")).strip().lower()
    phone_val = (payload.phone or (raw_identifier if not is_email else "")).strip()

    if not is_email:
        normalized_digits = "".join(ch for ch in phone_val if ch.isdigit())
        if len(normalized_digits) < 7:
            raise HTTPException(status_code=400, detail="Enter a valid email address or phone number")
        phone_val = normalized_digits
        if not email_val:
            email_val = f"{phone_val}@phone.civicresolve.local"

    new_user = create_citizen_user(
        full_name=name,
        email=email_val,
        phone=phone_val or None,
        password_hash=hash_password(payload.password),
    )

    return {
        "message": "Account created successfully. Please log in with your credentials.",
        "user": _user_public_dict(new_user),
    }


@router.post("/citizen/login", response_model=Token)
def citizen_login(login_data: UserLogin):
    identifier = (login_data.identifier or login_data.email or "").strip()
    if not identifier or not login_data.password:
        raise HTTPException(status_code=400, detail="Email/phone and password are required")

    citizen = find_user_for_login(identifier, "citizen")
    if not citizen or not verify_password(login_data.password, citizen.password_hash or ""):
        raise HTTPException(status_code=401, detail="Invalid email/phone or password")

    token = create_access_token(
        subject=citizen.id,
        role="citizen",
        email=citizen.email,
        name=citizen.name,
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": "citizen",
        "user": _user_public_dict(citizen),
    }


@router.get("/me", response_model=User)
def get_me(user: User = Depends(get_current_user)):
    return user
