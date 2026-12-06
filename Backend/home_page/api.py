from fastapi import HTTPException,APIRouter
from Backend.schema import *
from Backend.schema import userRequest
from Backend.login.token import verify_access_token




router1 = APIRouter()

@router1.post("/homepage/request/{thread_id}")
def home_page(data:userRequest):
    if verify_access_token(data.token):
        return {"valid_token": True ,"message":"Hi"}


