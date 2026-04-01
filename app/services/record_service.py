from collections import defaultdict 
from datetime import date 
from typing import List 
from app .models .record import FinancialRecord ,RecordType 
def compute_summary (records :List [FinancialRecord ])->dict :
    total_income =sum (r .amount for r in records if r .type ==RecordType .income )
    total_expenses =sum (r .amount for r in records if r .type ==RecordType .expense )
    return {
    "total_income":round (total_income ,2 ),
    "total_expenses":round (total_expenses ,2 ),
    "net_balance":round (total_income -total_expenses ,2 ),
    "total_records":len (records ),
    }
def compute_by_category (records :List [FinancialRecord ])->List [dict ]:
    buckets :dict =defaultdict (lambda :{"income":0.0 ,"expense":0.0 })
    for r in records :
        buckets [r .category ][r .type .value ]+=r .amount 
    result =[]
    for category ,totals in buckets .items ():
        result .append (
        {
        "category":category ,
        "income":round (totals ["income"],2 ),
        "expense":round (totals ["expense"],2 ),
        "net":round (totals ["income"]-totals ["expense"],2 ),
        }
        )
    return sorted (result ,key =lambda x :x ["category"])
def compute_monthly_trends (records :List [FinancialRecord ])->List [dict ]:
    buckets :dict =defaultdict (lambda :{"income":0.0 ,"expense":0.0 })
    for r in records :
        key =r .date .strftime ("%Y-%m")
        buckets [key ][r .type .value ]+=r .amount 
    result =[]
    for month ,totals in sorted (buckets .items ()):
        result .append (
        {
        "month":month ,
        "income":round (totals ["income"],2 ),
        "expense":round (totals ["expense"],2 ),
        "net":round (totals ["income"]-totals ["expense"],2 ),
        }
        )
    return result 
