from typing import List 
from fastapi import APIRouter ,Depends ,Query 
from sqlalchemy .orm import Session 
from app .database import get_db 
from app .dependencies .auth import require_roles 
from app .models .record import FinancialRecord 
from app .models .user import Role 
from app .services .record_service import (
compute_by_category ,
compute_monthly_trends ,
compute_summary ,
)
router =APIRouter (prefix ="/dashboard",tags =["Dashboard"])
_read_access =Depends (require_roles (Role .viewer ,Role .analyst ,Role .admin ))
def _active_records (db :Session ):
    return db .query (FinancialRecord ).filter (FinancialRecord .is_deleted ==False ).all ()
@router .get ("/summary",dependencies =[_read_access ])
def summary (db :Session =Depends (get_db )):
    return compute_summary (_active_records (db ))
@router .get ("/by-category",dependencies =[_read_access ])
def by_category (db :Session =Depends (get_db )):
    return compute_by_category (_active_records (db ))
@router .get ("/trends",dependencies =[_read_access ])
def monthly_trends (db :Session =Depends (get_db )):
    return compute_monthly_trends (_active_records (db ))
@router .get ("/recent",dependencies =[_read_access ])
def recent_activity (
db :Session =Depends (get_db ),
limit :int =Query (10 ,ge =1 ,le =100 ,description ="Number of recent records to return"),
):
    records =(
    db .query (FinancialRecord )
    .filter (FinancialRecord .is_deleted ==False )
    .order_by (FinancialRecord .date .desc (),FinancialRecord .id .desc ())
    .limit (limit )
    .all ()
    )
    return [
    {
    "id":r .id ,
    "amount":r .amount ,
    "type":r .type .value ,
    "category":r .category ,
    "date":r .date .isoformat (),
    "notes":r .notes ,
    }
    for r in records 
    ]
