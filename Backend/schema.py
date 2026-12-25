from pydantic import BaseModel, EmailStr

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class addNewUser(BaseModel):
    full_name : str
    email : EmailStr
    password : str
    phone_number : str

class userRequest(BaseModel):
    user_prompt : str
    token : str
    thread_id : str

class travel_search_input(Base_model):
    source: str = Field(min_length=2, max_length=100)
    destination: str = Field(min_length=2, max_length=100)
    travel_date: date
    token: str
    thread_id: str
    