from typing import List 
from fastapi import APIRouter ,Depends ,HTTPException ,status 
from sqlalchemy .orm import Session 
from app .database import get_db 
from app .dependencies .auth import get_current_user ,require_roles 
from app .models .user import Role ,User 
from app .schemas .user import UserOut ,UserUpdate 
router =APIRouter (prefix ="/users",tags =["Users"])
_admin_only =Depends (require_roles (Role .admin ))
@router .get ("",response_model =List [UserOut ],dependencies =[_admin_only ])
def list_users (db :Session =Depends (get_db )):
    return db .query (User ).all ()
@router .get ("/me",response_model =UserOut )
def get_me (current_user :User =Depends (get_current_user )):
    return current_user 
@router .get ("/{user_id}",response_model =UserOut ,dependencies =[_admin_only ])
def get_user (user_id :int ,db :Session =Depends (get_db )):
    user =db .get (User ,user_id )
    if not user :
        raise HTTPException (status_code =status .HTTP_404_NOT_FOUND ,detail ="User not found.")
    return user 
@router .patch ("/{user_id}",response_model =UserOut ,dependencies =[_admin_only ])
def update_user (user_id :int ,payload :UserUpdate ,db :Session =Depends (get_db )):
    user =db .get (User ,user_id )
    if not user :
        raise HTTPException (status_code =status .HTTP_404_NOT_FOUND ,detail ="User not found.")
    update_data =payload .model_dump (exclude_unset =True )
    for field ,value in update_data .items ():
        setattr (user ,field ,value )
    db .commit ()
    db .refresh (user )
    return user 
@router .delete ("/{user_id}",status_code =status .HTTP_204_NO_CONTENT ,dependencies =[_admin_only ])
def deactivate_user (user_id :int ,db :Session =Depends (get_db )):
    user =db .get (User ,user_id )
    if not user :
        raise HTTPException (status_code =status .HTTP_404_NOT_FOUND ,detail ="User not found.")
    user .is_active =False 
    db .commit ()
