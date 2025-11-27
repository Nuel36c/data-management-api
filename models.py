from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean
from database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key = True, index = True)
    name= Column(String, nullable= False)
    email= Column(String, unique= True, nullable = False, index = True)
    age = Column(Integer, nullable = True)
    hashed_password = Column(String, nullable= False)
    gender = Column(String, nullable = True)
    is_active = Column(Boolean, default = True)
    