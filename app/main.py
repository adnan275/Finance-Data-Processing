from contextlib import asynccontextmanager 
from fastapi import FastAPI ,Request ,status 
from fastapi .exceptions import RequestValidationError 
from fastapi .responses import JSONResponse ,FileResponse 
from fastapi .staticfiles import StaticFiles 
import os 
from app .database import Base ,engine 
from app .routers .auth import router as auth_router 
from app .routers .dashboard import router as dashboard_router 
from app .routers .records import router as records_router 
from app .routers .users import router as users_router 
@asynccontextmanager 
async def lifespan (app :FastAPI ):
    Base .metadata .create_all (bind =engine )
    yield 
app =FastAPI (
title ="Finance Data Processing & Access Control API",
description =(
"Backend for a finance dashboard system with role-based access control.\n\n"
"**Roles**\n"
"- `viewer` — read records and dashboards\n"
"- `analyst` — read records and dashboards (extended insights)\n"
"- `admin` — full access: manage users, create/update/delete records\n\n"
"**Quick start**: run `python seed.py` to populate demo data, then log in via "
"`POST /auth/login` using `admin@demo.com / demo1234` and click *Authorize* above."
),
version ="1.0.0",
lifespan =lifespan ,
)
app .include_router (auth_router )
app .include_router (users_router )
app .include_router (records_router )
app .include_router (dashboard_router )
@app .exception_handler (RequestValidationError )
async def validation_error_handler (request :Request ,exc :RequestValidationError ):
    errors =[]
    for error in exc .errors ():
        loc =" → ".join (str (l )for l in error ["loc"]if l !="body")
        errors .append ({"field":loc or "body","message":error ["msg"]})
    return JSONResponse (
    status_code =status .HTTP_422_UNPROCESSABLE_ENTITY ,
    content ={"detail":"Validation failed","errors":errors },
    )
STATIC_DIR =os .path .join (os .path .dirname (os .path .dirname (__file__ )),"static")
app .mount ("/static",StaticFiles (directory =STATIC_DIR ),name ="static")
@app .get ("/",tags =["Frontend"])
def serve_index ():
    return FileResponse (os .path .join (STATIC_DIR ,"index.html"))
@app .get ("/dashboard",tags =["Frontend"])
def serve_dashboard ():
    return FileResponse (os .path .join (STATIC_DIR ,"dashboard.html"))
@app .get ("/style.css",include_in_schema =False )
def serve_css ():
    return FileResponse (os .path .join (STATIC_DIR ,"style.css"))
@app .get ("/app.js",include_in_schema =False )
def serve_js ():
    return FileResponse (os .path .join (STATIC_DIR ,"app.js"))
