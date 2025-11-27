from typing import Optional, List
from pydantic import BaseModel, EmailStr


#Schema for base user data
class UserData(BaseModel):
    name: str
    email: EmailStr
    age: Optional[int] = None
    gender: Optional[str] = None
    is_active: bool = True
    
#Schema to create new user     
class UserCreate(UserData):
    password: str    
 
#Schema to update user data       
class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] =None
    age: Optional[int] = None
    is_active: Optional[bool] =None
    

class UserResponse(UserData):
    id: int
    
    class Config:
        from_attributes = True  # Allows reading data from ORM models
        
#Schema fo user login   
class UserLogin(BaseModel):
    email: EmailStr
    password: str
    
#Schema for token
class Token(BaseModel):
    access_token: str
    token_type: str