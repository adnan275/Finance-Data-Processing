from typing import List 
from fastapi import Depends ,HTTPException ,status 
from fastapi .security import HTTPAuthorizationCredentials ,HTTPBearer 
from sqlalchemy .orm import Session 
from app .database import get_db 
from app .models .user import Role ,User 
from app .services .auth_service import decode_access_token 
bearer_scheme =HTTPBearer ()
def get_current_user (
credentials :HTTPAuthorizationCredentials =Depends (bearer_scheme ),
db :Session =Depends (get_db ),
)->User :
    token =credentials .credentials 
    payload =decode_access_token (token )
    if payload is None :
        raise HTTPException (
        status_code =status .HTTP_401_UNAUTHORIZED ,
        detail ="Invalid or expired token",
        )
    user_id =int (payload ["sub"])
    user =db .get (User ,user_id )
    if user is None or not user .is_active :
        raise HTTPException (
        status_code =status .HTTP_401_UNAUTHORIZED ,
        detail ="User not found or deactivated",
        )
    return user 
def require_roles (*roles :Role ):
    def _check (current_user :User =Depends (get_current_user ))->User :
        if current_user .role not in roles :
            raise HTTPException (
            status_code =status .HTTP_403_FORBIDDEN ,
            detail =(
            f"Access denied. Required role(s): "
            f"{', '.join (r .value for r in roles )}."
            ),
            )
        return current_user 
    return _check 
