from fastapi import APIRouter ,Depends ,HTTPException ,status 
from sqlalchemy .orm import Session 
from app .database import get_db 
from app .models .user import User 
from app .schemas .user import TokenOut ,UserLogin ,UserOut ,UserRegister 
from app .services .auth_service import create_access_token ,hash_password ,verify_password 
router =APIRouter (prefix ="/auth",tags =["Auth"])
@router .post ("/register",response_model =UserOut ,status_code =status .HTTP_201_CREATED )
def register (payload :UserRegister ,db :Session =Depends (get_db )):
    existing =db .query (User ).filter (User .email ==payload .email ).first ()
    if existing :
        raise HTTPException (
        status_code =status .HTTP_409_CONFLICT ,
        detail ="Email is already registered.",
        )
    user =User (
    full_name =payload .full_name ,
    email =payload .email ,
    hashed_password =hash_password (payload .password ),
    role =payload .role ,
    )
    db .add (user )
    db .commit ()
    db .refresh (user )
    return user 
@router .post ("/login",response_model =TokenOut )
def login (payload :UserLogin ,db :Session =Depends (get_db )):
    user =db .query (User ).filter (User .email ==payload .email ).first ()
    if not user or not verify_password (payload .password ,user .hashed_password ):
        raise HTTPException (
        status_code =status .HTTP_401_UNAUTHORIZED ,
        detail ="Incorrect email or password.",
        )
    if not user .is_active :
        raise HTTPException (
        status_code =status .HTTP_403_FORBIDDEN ,
        detail ="Account is deactivated. Contact an administrator.",
        )
    token =create_access_token (subject =user .id ,role =user .role .value )
    return {"access_token":token ,"token_type":"bearer"}
