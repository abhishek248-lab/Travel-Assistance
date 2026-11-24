import sys
import os


sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from fastapi import HTTPException, APIRouter
from Backend.schema import LoginRequest, addNewUser
from Backend.login.token import create_access_token 
from Database.database import get_user_by_email, create_user
from pwdlib import PasswordHash
from datetime import datetime

router = APIRouter()
pwd_context = PasswordHash.recommended()

@router.post("/api/v1/auth/login")
async def user_login(user_info: LoginRequest):

    user = await get_user_by_email(user_info.email)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Account does not exist Create a account"
        )

    if not pwd_context.verify(user_info.password, user[3]):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    user_id = user[0]
    access_token = await create_access_token(user_id)
    
    if access_token :
        return {
            "logged_in": True,
            "message": "Login successful",
            "access_token" : access_token
        }
    else:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )




@router.post("/api/v1/create_account")
async def create_account(user_details: addNewUser):
    
    user = await get_user_by_email(user_details.email)

    if user :
        return {
            "create_account" : False,
            "message" : "User already exist"
        }  
    
    hashed_pw = pwd_context.hash(user_details.password)

    user_info = {
        "full_name" : user_details.full_name,
        "email" : user_details.email,
        "password" : hashed_pw,
        "phone_number" : user_details.phone_number
    }

    result = await create_user(user_info)

    if result["result"] == "success":
        return {
            "create_account": True,
            "message": "Account Created Successfully"
        }
    else:
        return {
            "create_account": False,
            "message": "Failed to create account"
        }
    