from pydantic import BaseModel, EmailStr

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class addNewUser(BaseModel):
    full_name : str
    email : EmailStr
    password : str
    phone_number : str