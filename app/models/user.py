import enum 
from sqlalchemy import Boolean ,Column ,Enum ,Integer ,String 
from app .database import Base 
class Role (str ,enum .Enum ):
    viewer ="viewer"
    analyst ="analyst"
    admin ="admin"
class User (Base ):
    __tablename__ ="users"
    id =Column (Integer ,primary_key =True ,index =True )
    full_name =Column (String (128 ),nullable =False )
    email =Column (String (256 ),unique =True ,index =True ,nullable =False )
    hashed_password =Column (String ,nullable =False )
    role =Column (Enum (Role ),default =Role .viewer ,nullable =False )
    is_active =Column (Boolean ,default =True ,nullable =False )
