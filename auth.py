"""
Stage 3 + 4: the guard.

get_current_user is a FastAPI dependency - the Python equivalent of Express
middleware. Any route that declares `user = Depends(get_current_user)` gets
guarded the same way, without re-writing the token check. Applying HTTPBearer
also makes the Authorize padlock appear in Swagger UI (Stage 5) automatically.
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.config import supabase

# auto_error=False lets us return our own {"error": ...} JSON body instead of
# FastAPI's default 403 "Not authenticated" shape when the header is missing.
bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
):
    # Stage 2: header missing, malformed, or has no token -> 401
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "Access token required"},
        )

    token = credentials.credentials

    # Stage 3: ask Supabase whether the token is real. This is a network call,
    # so a positive answer is trustworthy (unlike just decoding the JWT locally).
    try:
        response = supabase.auth.get_user(token)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "Invalid or expired token"},
        )

    if response is None or response.user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "Invalid or expired token"},
        )

    # Attach the verified user + the raw token (logout needs the token too)
    return {"user": response.user, "token": token}
