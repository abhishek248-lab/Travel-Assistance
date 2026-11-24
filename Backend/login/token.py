import os, secrets, jwt
from dotenv import load_dotenv,set_key
from datetime import datetime,timedelta,timezone
from fastapi import Depends,HTTPException
from fastapi.security import HTTPBearer



def generate_secret_key():

    load_dotenv(r"C:\Users\ABHISHEK\Documents\Travel-Assistance\.venv\.env")
    if not os.getenv("SECRET_KEY"):
        secret_key = secrets.token_hex(32)
        set_key(r"C:\Users\ABHISHEK\Documents\Travel-Assistance\.venv\.env","SECRET_KEY",secret_key)

    return os.getenv("secret_key")



async def create_access_token(user_id:int):
    
    payload = {
        "sub" : str(user_id),
        "exp" : datetime.now(timezone.utc) + timedelta(minutes = 30)
    }
    
    token  = jwt.encode(
        payload,
        generate_secret_key(),
        algorithm = "HS256"
    )

    return token

        

def verify_access_token(token:str):

    payload = jwt.decode(
        token,
        generate_secret_key(),
        algorithms = "HS256"
    ) 

    return payload['sub']



security = HTTPBearer()  

async def get_current_user(credential = Depends(security)):
    token = credential.credentials
    id = verify_access_token(token)
    
    if not id :
        raise HTTPException(
            status_code=401,
            details = "Invalid or expired token"
        )
    
    return id

