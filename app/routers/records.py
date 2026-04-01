from datetime import date 
from typing import List ,Optional 
from fastapi import APIRouter ,Depends ,HTTPException ,Query ,status 
from sqlalchemy .orm import Session 
from app .database import get_db 
from app .dependencies .auth import get_current_user ,require_roles 
from app .models .record import FinancialRecord ,RecordType 
from app .models .user import Role ,User 
from app .schemas .record import RecordCreate ,RecordOut ,RecordUpdate 
router =APIRouter (prefix ="/records",tags =["Financial Records"])
_viewer_and_above =Depends (require_roles (Role .viewer ,Role .analyst ,Role .admin ))
_admin_only =Depends (require_roles (Role .admin ))
@router .post ("",response_model =RecordOut ,status_code =status .HTTP_201_CREATED )
def create_record (
payload :RecordCreate ,
db :Session =Depends (get_db ),
current_user :User =Depends (require_roles (Role .admin )),
):
    record =FinancialRecord (**payload .model_dump (),created_by =current_user .id )
    db .add (record )
    db .commit ()
    db .refresh (record )
    return record 
@router .get ("",response_model =List [RecordOut ],dependencies =[_viewer_and_above ])
def list_records (
db :Session =Depends (get_db ),
type :Optional [RecordType ]=Query (None ,description ="Filter by type: income | expense"),
category :Optional [str ]=Query (None ,description ="Filter by category (case-insensitive)"),
date_from :Optional [date ]=Query (None ,description ="Filter records on or after this date"),
date_to :Optional [date ]=Query (None ,description ="Filter records on or before this date"),
page :int =Query (1 ,ge =1 ,description ="Page number (1-indexed)"),
page_size :int =Query (20 ,ge =1 ,le =100 ,description ="Records per page"),
):
    query =db .query (FinancialRecord ).filter (FinancialRecord .is_deleted ==False )
    if type :
        query =query .filter (FinancialRecord .type ==type )
    if category :
        query =query .filter (FinancialRecord .category .ilike (f"%{category }%"))
    if date_from :
        query =query .filter (FinancialRecord .date >=date_from )
    if date_to :
        query =query .filter (FinancialRecord .date <=date_to )
    offset =(page -1 )*page_size 
    return query .order_by (FinancialRecord .date .desc ()).offset (offset ).limit (page_size ).all ()
@router .get ("/{record_id}",response_model =RecordOut ,dependencies =[_viewer_and_above ])
def get_record (record_id :int ,db :Session =Depends (get_db )):
    record =db .query (FinancialRecord ).filter (
    FinancialRecord .id ==record_id ,
    FinancialRecord .is_deleted ==False ,
    ).first ()
    if not record :
        raise HTTPException (status_code =status .HTTP_404_NOT_FOUND ,detail ="Record not found.")
    return record 
@router .patch ("/{record_id}",response_model =RecordOut )
def update_record (
record_id :int ,
payload :RecordUpdate ,
db :Session =Depends (get_db ),
current_user :User =Depends (require_roles (Role .admin )),
):
    record =db .query (FinancialRecord ).filter (
    FinancialRecord .id ==record_id ,
    FinancialRecord .is_deleted ==False ,
    ).first ()
    if not record :
        raise HTTPException (status_code =status .HTTP_404_NOT_FOUND ,detail ="Record not found.")
    update_data =payload .model_dump (exclude_unset =True )
    for field ,value in update_data .items ():
        setattr (record ,field ,value )
    db .commit ()
    db .refresh (record )
    return record 
@router .delete ("/{record_id}",status_code =status .HTTP_204_NO_CONTENT )
def delete_record (
record_id :int ,
db :Session =Depends (get_db ),
current_user :User =Depends (require_roles (Role .admin )),
):
    record =db .query (FinancialRecord ).filter (
    FinancialRecord .id ==record_id ,
    FinancialRecord .is_deleted ==False ,
    ).first ()
    if not record :
        raise HTTPException (status_code =status .HTTP_404_NOT_FOUND ,detail ="Record not found.")
    record .is_deleted =True 
    db .commit ()
