"""Stage 1: signup & login. Stage 4: logout (protected by the guard)."""
from fastapi import APIRouter, Depends, HTTPException, status

from app.config import supabase
from app.models import Credentials
from app.auth import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(body: Credentials):
    # The server never trusts the client - re-validate even though Pydantic
    # already requires the fields to be present.
    if not body.email or not body.password:
        raise HTTPException(status_code=400, detail={"error": "Email and password are required"})

    try:
        result = supabase.auth.sign_up({"email": body.email, "password": body.password})
    except Exception as e:
        raise HTTPException(status_code=400, detail={"error": str(e)})

    return {"user": result.user}


@router.post("/login")
def login(body: Credentials):
    if not body.email or not body.password:
        raise HTTPException(status_code=400, detail={"error": "Email and password are required"})

    try:
        result = supabase.auth.sign_in_with_password(
            {"email": body.email, "password": body.password}
        )
    except Exception:
        raise HTTPException(
            status_code=401, detail={"error": "Invalid login credentials"}
        )

    return {
        "access_token": result.session.access_token,
        "refresh_token": result.session.refresh_token,
    }


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(current=Depends(get_current_user)):
    # Protected: only a caller with a valid token can log out.
    try:
        supabase.auth.sign_out()
    except Exception:
        pass  # sign-out is best-effort; token is client-side invalidated regardless
    return None
