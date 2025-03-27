from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from authlib.jose import JsonWebToken, JWTClaims
from authlib.jose.errors import JoseError, ExpiredTokenError
import requests
import os
from typing import Dict, List, Callable, TypeVar, Any
from cachetools import TTLCache, cached
from contextvars import ContextVar
from functools import wraps

# Context variable to store the current user in the request lifecycle
current_user_context = ContextVar('current_user', default=None)

# Cache for JWKS data
jwks_cache = TTLCache(maxsize=1, ttl=3600)

# OAuth2 scheme for Swagger UI
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")

# Initialize JWT verifier
jwt = JsonWebToken(['RS256'])

@cached(cache=jwks_cache)
def get_jwks():
    """Fetch JWKS with caching"""
    jwks_url = os.getenv("OIDC_PUBLIC_KEY")
    print(f"Fetching JWKS from {jwks_url}")
    resp = requests.get(jwks_url)
    if resp.status_code != 200:
        print(f"Failed to fetch JWKS: {resp.status_code} - {resp.text}")
        raise HTTPException(status_code=500, detail="Failed to fetch JWKS")
    jwks = resp.json()
    print(f"JWKS fetched successfully, found {len(jwks.get('keys', []))} keys")
    return jwks

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """Verify token and extract user info"""
    try:
        jwks = get_jwks()
        claims = jwt.decode(token, jwks)
        claims.validate()  # Validates exp, iss, etc.
        
        # Extract Keycloak roles
        roles = []
        if "realm_access" in claims and "roles" in claims["realm_access"]:
            roles = claims["realm_access"]["roles"]
            
        # Create user data
        user_data = {
            "id": claims.get("preferred_username", claims.get("sub")),
            "email": claims.get("email", ""),
            "name": claims.get("name", ""),
            "roles": roles or ["user"]
        }
        
        # Store in context for use in implementation classes
        current_user_context.set(user_data)
        
        return user_data
        
    except ExpiredTokenError:
        raise HTTPException(status_code=401, detail="Token expired")
    except JoseError as e:
        raise HTTPException(status_code=401, detail=str(e))

def get_current_user_from_context():
    """Get the current user from context"""
    user = current_user_context.get()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    return user

def check_role(required_roles: List[str], error_message: str = None):
    """
    Check if the current user has any of the required roles
    
    Args:
        required_roles: List of roles, any of which would grant access
        error_message: Custom error message (optional)
        
    Raises:
        HTTPException: If the user doesn't have any of the required roles
    """
    user = get_current_user_from_context()
    user_roles = user.get("roles", [])
    
    if not any(role in required_roles for role in user_roles):
        message = error_message or f"User lacks required role(s): {', '.join(required_roles)}"
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=message
        )
    return user

# Type variables for function decorator
T = TypeVar('T')
F = TypeVar('F', bound=Callable[..., Any])

def require_role(required_roles: List[str], error_message: str = None) -> Callable[[F], F]:
    """
    Decorator to require specific roles for a function
    
    Usage:
        @require_role(['admin', 'manager'])
        async def my_function():
            ...
    """
    def decorator(func: F) -> F:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            check_role(required_roles, error_message)
            return await func(*args, **kwargs)
        return wrapper
    return decorator
