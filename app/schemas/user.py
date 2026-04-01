from datetime import datetime 
from typing import Optional 
from pydantic import BaseModel ,EmailStr 
from app .models .user import Role 
class UserRegister (BaseModel ):
    full_name :str 
    email :EmailStr 
    password :str 
    role :Role =Role .viewer 
class UserLogin (BaseModel ):
    email :EmailStr 
    password :str 
class UserUpdate (BaseModel ):
    full_name :Optional [str ]=None 
    role :Optional [Role ]=None 
    is_active :Optional [bool ]=None 
class UserOut (BaseModel ):
    id :int 
    full_name :str 
    email :EmailStr 
    role :Role 
    is_active :bool 
    model_config ={"from_attributes":True }
class TokenOut (BaseModel ):
    access_token :str 
    token_type :str ="bearer"
