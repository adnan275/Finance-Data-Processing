import bcrypt 
from datetime import datetime ,timedelta ,timezone 
from typing import Optional 
from jose import JWTError ,jwt 
from app .config import settings 
def hash_password (plain :str )->str :
    salt =bcrypt .gensalt ()
    hashed =bcrypt .hashpw (plain .encode ("utf-8"),salt )
    return hashed .decode ("utf-8")
def verify_password (plain :str ,hashed :str )->bool :
    return bcrypt .checkpw (plain .encode ("utf-8"),hashed .encode ("utf-8"))
def create_access_token (subject :int ,role :str )->str :
    expire =datetime .now (timezone .utc )+timedelta (
    minutes =settings .ACCESS_TOKEN_EXPIRE_MINUTES 
    )
    payload ={"sub":str (subject ),"role":role ,"exp":expire }
    return jwt .encode (payload ,settings .SECRET_KEY ,algorithm =settings .ALGORITHM )
def decode_access_token (token :str )->Optional [dict ]:
    try :
        return jwt .decode (token ,settings .SECRET_KEY ,algorithms =[settings .ALGORITHM ])
    except JWTError :
        return None 
