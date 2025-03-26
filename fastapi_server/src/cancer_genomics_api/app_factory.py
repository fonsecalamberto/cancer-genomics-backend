from fastapi import FastAPI, Depends, HTTPException, status
from starlette.middleware.sessions import SessionMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
import httpx
import os

from cancer_genomics_api.auth_middleware import get_current_user, current_user_context

class ResetContextMiddleware(BaseHTTPMiddleware):
    """Middleware to reset the context variable between requests"""
    
    async def dispatch(self, request, call_next):
        # Reset the context before each request
        token = current_user_context.set(None)
        try:
            # Process the request
            response = await call_next(request)
            return response
        finally:
            # Reset the context after the request
            current_user_context.reset(token)

def setup_auth(app: FastAPI):
    """
    Configure authentication for a FastAPI app
    This keeps all the auth setup code in one place, separate from the auto-generated main.py
    """
    # Add session middleware for OAuth flow
    app.add_middleware(SessionMiddleware, secret_key=os.getenv("SESSION_SECRET_KEY", "secret"))
    
    # Add middleware to reset the context between requests
    app.add_middleware(ResetContextMiddleware)

    # Configure error handlers
    @app.exception_handler(401)
    async def unauthorized_error_handler(request, exc):
        return JSONResponse(
            status_code=401,
            content={"detail": "Authentication required"},
            headers={"WWW-Authenticate": "Bearer"}
        )

    @app.exception_handler(500)
    async def server_error_handler(request, exc):
        return JSONResponse(
            status_code=500,
            content={"detail": str(exc)}
        )

    # Add token endpoint for Swagger UI authentication
    @app.post("/token")
    async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
        """
        Get an access token using client credentials.
        This endpoint is used by Swagger UI for authentication.
        """
        try:
            # Use password flow to authenticate as a user
            data = {
                "grant_type": "password",
                "client_id": os.getenv("OIDC_CLIENT_ID"),
                "client_secret": os.getenv("OIDC_CLIENT_SECRET"),
                "username": form_data.username,  # From the Swagger UI form
                "password": form_data.password,  # From the Swagger UI form
                "scope": "openid profile email"
            }
            
            # Make the token request
            async with httpx.AsyncClient() as client:
                token_url = os.getenv("OIDC_TOKEN_URL")
                print(f"Making token request to {token_url}")
                
                response = await client.post(token_url, data=data)
                if response.status_code == 200:
                    token_data = response.json()
                    print(f"Token obtained successfully")
                    
                    # Ensure the response has the format expected by FastAPI's OAuth2 system
                    if "token_type" not in token_data or token_data["token_type"].lower() != "bearer":
                        token_data["token_type"] = "bearer"
                    
                    return token_data
                else:
                    print(f"Token request failed: {response.status_code} - {response.text}")
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=f"Authentication failed",
                        headers={"WWW-Authenticate": "Bearer"},
                    )
        except Exception as e:
            print(f"Token error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Authentication failed: {str(e)}",
                headers={"WWW-Authenticate": "Bearer"},
            )

    # User info endpoint
    @app.get("/me", summary="Get current user information")
    async def get_me(current_user: dict = Depends(get_current_user)):
        """Get information about the currently authenticated user"""
        return current_user

def get_dependencies():
    """
    Return the dependencies to apply to routers
    """
    return [Depends(get_current_user)] 