from fastapi import HTTPException,APIRouter
from Backend.schema import *
from Backend.schema import userRequest
from Backend.login.token import verify_access_token




router = APIRouter()

@router.get("/home_page")
def home_page(data:userRequest):
    if verify_access_token(data.token):
        


