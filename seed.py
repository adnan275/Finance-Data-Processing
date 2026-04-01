from datetime import date ,timedelta 
import sys 
import os 
sys .path .insert (0 ,os .path .dirname (__file__ ))
from app .database import Base ,SessionLocal ,engine 
from app .models .user import User ,Role 
from app .models .record import FinancialRecord ,RecordType 
from app .services .auth_service import hash_password 
DEMO_PASSWORD ="demo1234"
DEMO_USERS =[
{"full_name":"Alice Viewer","email":"viewer@demo.com","role":Role .viewer },
{"full_name":"Bob Analyst","email":"analyst@demo.com","role":Role .analyst },
{"full_name":"Carol Admin","email":"admin@demo.com","role":Role .admin },
]
today =date .today ()
DEMO_RECORDS =[
{"amount":85000.00 ,"type":RecordType .income ,"category":"Salary","date":today -timedelta (days =1 ),"notes":"Monthly salary - March"},
{"amount":12000.00 ,"type":RecordType .income ,"category":"Freelance","date":today -timedelta (days =5 ),"notes":"Design contract payment"},
{"amount":3500.00 ,"type":RecordType .income ,"category":"Investments","date":today -timedelta (days =10 ),"notes":"Dividend income"},
{"amount":5000.00 ,"type":RecordType .income ,"category":"Freelance","date":today -timedelta (days =35 ),"notes":"Consulting fees"},
{"amount":85000.00 ,"type":RecordType .income ,"category":"Salary","date":today -timedelta (days =32 ),"notes":"Monthly salary - February"},
{"amount":2200.00 ,"type":RecordType .income ,"category":"Investments","date":today -timedelta (days =40 ),"notes":"Mutual fund return"},
{"amount":85000.00 ,"type":RecordType .income ,"category":"Salary","date":today -timedelta (days =62 ),"notes":"Monthly salary - January"},
{"amount":8000.00 ,"type":RecordType .income ,"category":"Freelance","date":today -timedelta (days =65 ),"notes":"Mobile app project"},
{"amount":22000.00 ,"type":RecordType .expense ,"category":"Rent","date":today -timedelta (days =2 ),"notes":"Monthly rent - March"},
{"amount":4800.00 ,"type":RecordType .expense ,"category":"Groceries","date":today -timedelta (days =3 ),"notes":"Weekly grocery run"},
{"amount":1500.00 ,"type":RecordType .expense ,"category":"Utilities","date":today -timedelta (days =6 ),"notes":"Electricity and internet"},
{"amount":2300.00 ,"type":RecordType .expense ,"category":"Transport","date":today -timedelta (days =8 ),"notes":"Fuel and Uber"},
{"amount":9500.00 ,"type":RecordType .expense ,"category":"Healthcare","date":today -timedelta (days =12 ),"notes":"Annual health check-up"},
{"amount":3200.00 ,"type":RecordType .expense ,"category":"Entertainment","date":today -timedelta (days =15 ),"notes":"OTT + dining out"},
{"amount":22000.00 ,"type":RecordType .expense ,"category":"Rent","date":today -timedelta (days =33 ),"notes":"Monthly rent - February"},
{"amount":5100.00 ,"type":RecordType .expense ,"category":"Groceries","date":today -timedelta (days =36 ),"notes":"Grocery + household items"},
{"amount":1400.00 ,"type":RecordType .expense ,"category":"Utilities","date":today -timedelta (days =37 ),"notes":"Water and gas"},
{"amount":11000.00 ,"type":RecordType .expense ,"category":"Education","date":today -timedelta (days =50 ),"notes":"Online course subscription"},
{"amount":22000.00 ,"type":RecordType .expense ,"category":"Rent","date":today -timedelta (days =63 ),"notes":"Monthly rent - January"},
{"amount":4600.00 ,"type":RecordType .expense ,"category":"Groceries","date":today -timedelta (days =66 ),"notes":"Grocery shopping"},
]
def seed ():
    print ("Creating database tables...")
    Base .metadata .create_all (bind =engine )
    db =SessionLocal ()
    try :
        created_users =[]
        for u in DEMO_USERS :
            existing =db .query (User ).filter (User .email ==u ["email"]).first ()
            if existing :
                print (f"  User already exists: {u ['email']} (skipped)")
                created_users .append (existing )
            else :
                user =User (
                full_name =u ["full_name"],
                email =u ["email"],
                hashed_password =hash_password (DEMO_PASSWORD ),
                role =u ["role"],
                )
                db .add (user )
                db .flush ()
                created_users .append (user )
                print (f"  Created user: {u ['email']} (role={u ['role'].value })")
        db .commit ()
        admin_user =next (u for u in created_users if u .role ==Role .admin )
        existing_count =db .query (FinancialRecord ).count ()
        if existing_count >0 :
            print (f"  {existing_count } records already exist (skipped seeding records)")
        else :
            for r in DEMO_RECORDS :
                record =FinancialRecord (**r ,created_by =admin_user .id )
                db .add (record )
            db .commit ()
            print (f"  Created {len (DEMO_RECORDS )} financial records")
        print ("\n✅ Seed complete!")
        print ("\nDemo credentials (password: demo1234)")
        print ("  viewer@demo.com   — role: viewer")
        print ("  analyst@demo.com  — role: analyst")
        print ("  admin@demo.com    — role: admin")
    finally :
        db .close ()
if __name__ =="__main__":
    seed ()
