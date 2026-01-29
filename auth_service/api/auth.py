from fastapi import APIRouter, HTTPException
import httpx
from shared.jwt import create_access_token

router = APIRouter()

@router.post("/google-login")
async def google_login(code: str):
    from auth_service.core.config import settings
    from auth_service.models.user import User

    async with httpx.AsyncClient() as client:
        # Exchange code for token
        token_res = await client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": "http://localhost:8000", # Setup env var for this in real app
            }
        )

    if token_res.status_code != 200:
        raise HTTPException(status_code=400, detail="Invalid Google auth code")

    token_data = token_res.json()
    access_token = token_data.get("access_token")

    # Get User Info
    async with httpx.AsyncClient() as client:
        user_res = await client.get(
            "https://www.googleapis.com/oauth2/v1/userinfo",
            headers={"Authorization": f"Bearer {access_token}"}
        )
    
    if user_res.status_code != 200:
        raise HTTPException(status_code=400, detail="Failed to get user info from Google")
        
    user_info = user_res.json()
    email = user_info.get("email")
    google_id = user_info.get("id")

    # Find or Create User
    user = await User.find_one(User.email == email)
    if not user:
        user = User(
            email=email, 
            google_id=google_id,
            full_name=user_info.get("name"),
            picture=user_info.get("picture")
        )
        await user.create()

    # Create JWT
    token = create_access_token({"sub": str(user.id), "email": user.email})
    return {"access_token": token, "token_type": "bearer"}

@router.get("/test-token")
def test_token():
    from shared.jwt import create_access_token
    token = create_access_token({"email": "test@payflow.dev"})
    return {"access_token": token}
