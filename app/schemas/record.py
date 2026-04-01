from datetime import date 
from typing import Optional 
from pydantic import BaseModel ,field_validator 
from app .models .record import RecordType 
class RecordCreate (BaseModel ):
    amount :float 
    type :RecordType 
    category :str 
    date :date 
    notes :Optional [str ]=None 
    @field_validator ("amount")
    @classmethod 
    def amount_must_be_positive (cls ,v :float )->float :
        if v <=0 :
            raise ValueError ("amount must be greater than zero")
        return v 
    @field_validator ("category")
    @classmethod 
    def category_not_empty (cls ,v :str )->str :
        if not v .strip ():
            raise ValueError ("category cannot be blank")
        return v .strip ()
class RecordUpdate (BaseModel ):
    amount :Optional [float ]=None 
    type :Optional [RecordType ]=None 
    category :Optional [str ]=None 
    date :Optional [date ]=None 
    notes :Optional [str ]=None 
    @field_validator ("amount")
    @classmethod 
    def amount_positive (cls ,v :Optional [float ])->Optional [float ]:
        if v is not None and v <=0 :
            raise ValueError ("amount must be greater than zero")
        return v 
class RecordOut (BaseModel ):
    id :int 
    amount :float 
    type :RecordType 
    category :str 
    date :date 
    notes :Optional [str ]
    created_by :int 
    model_config ={"from_attributes":True }
