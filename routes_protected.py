"""
Stage 3: /profile verifies the token via the guard.
Stage 4 checkpoint: /dashboard reuses the exact same guard, zero new auth code.
Stretch: /admin-only shows a real 403 (authenticated but not permitted) case.
"""
from fastapi import APIRouter, Depends, HTTPException, status

from app.auth import get_current_user

router = APIRouter(prefix="/protected", tags=["protected"])


@router.get("/profile")
def profile(current=Depends(get_current_user)):
    user = current["user"]
    return {
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at,
    }


@router.get("/dashboard")
def dashboard(current=Depends(get_current_user)):
    # Same guard as /profile - proves the middleware is reusable across routes.
    user = current["user"]
    return {"message": f"Welcome to your dashboard, {user.email}."}


@router.get("/admin-only")
def admin_only(current=Depends(get_current_user)):
    """
    401 = "I don't know you" (handled by get_current_user already).
    403 = "I know you, and you still may not." That's this route.

    Supabase stores custom roles in user.app_metadata (set via the dashboard
    or a server-side call using the service_role key - never from the client).
    """
    user = current["user"]
    role = (user.app_metadata or {}).get("role")

    if role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "Forbidden: admin role required"},
        )

    return {"message": f"Welcome, admin {user.email}."}
