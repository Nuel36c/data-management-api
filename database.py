from sqlalchemy import create_engine, Integer, String, Float, Column 
from sqlalchemy.orm import sessionmaker, declarative_base


        
DATABASE_URL = "sqlite:///./userdata.db"

engine = create_engine(DATABASE_URL, connect_args= {"check_same_thread": False})

SessionLocal = sessionmaker(autocommit= False, autoflush = False, bind= engine)

Base= declarative_base()

#Get Database
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()