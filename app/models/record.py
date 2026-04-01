import enum 
from datetime import date 
from sqlalchemy import Boolean ,Column ,Date ,Enum ,Float ,ForeignKey ,Integer ,String ,Text 
from app .database import Base 
class RecordType (str ,enum .Enum ):
    income ="income"
    expense ="expense"
class FinancialRecord (Base ):
    __tablename__ ="financial_records"
    id =Column (Integer ,primary_key =True ,index =True )
    amount =Column (Float ,nullable =False )
    type =Column (Enum (RecordType ),nullable =False )
    category =Column (String (64 ),nullable =False )
    date =Column (Date ,nullable =False ,default =date .today )
    notes =Column (Text ,nullable =True )
    created_by =Column (Integer ,ForeignKey ("users.id"),nullable =False )
    is_deleted =Column (Boolean ,default =False ,nullable =False )
