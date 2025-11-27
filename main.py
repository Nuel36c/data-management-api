from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy.orm import Session
import asyncio
from datetime import timedelta
from fastapi.security import OAuth2PasswordRequestForm

from typing import List
from database import engine, SessionLocal, Base, get_db
from models import User

import schemas
import models
from auth import (pwd_context, oauth2_scheme, hash_password, verify_password, create_token, get_current_user, get_current_active_user, authenticate_user,
ACCESS_TOKEN_EXPIRE_MINUTES)

from schemas import UserLogin, UserUpdate, UserData, UserCreate, Token, UserResponse



#Tables for database
Base.metadata.create_all(bind= engine)

#Start API 
app = FastAPI(title = "User Management API")
                     
                                                                           
@app.get("/")
def root():
    return {"message": "Welcome To User Management API", "endpoints": {
            "register": "POST /register",
            "login": "POST /login",
            "me": "GET /users/me (protected)",
            "all_users": "GET /users/ (protected)"
        }}




#Create a new user
@app.post("/users", response_model= UserResponse, status_code= status.HTTP_201_CREATED)
async def create_user(user: schemas.UserCreate, db: Session= Depends(get_db)):
    #check if email exists 
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail = "Email already exists")
        
    # Create user with hashed password
    hashed_pw = hash_password(user.password)
    new_user = User(
            name=user.name,
            email=user.email,
            hashed_password=hashed_pw,
            age=user.age,
            is_active=user.is_active
        )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User created successfully", "id": new_user.id,
        "name": new_user.name,
        "email": new_user.email}
"""    except Exception as e:
        print(f"Error: {e}")  # Check what specific error occurs
        raise HTTPException(status_code=500, detail=str(e))"""

# LOGIN - Get JWT token (public)
"""@app.post("/login", response_model = Token)
async def login(user_login: UserLogin, db: Session = Depends(get_db)):
    user = authenticate_user(db, user_login.email, user_login.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_token(
        data={"sub": user.email}, 
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}"""
    
@app.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),  # Changed this line
    db: Session = Depends(get_db)
):
    # form_data.username will contain the email (just named "username" by OAuth2 standard)
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_token(
        data={"sub": user.email}, 
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/users/me", response_model = UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return {"id": current_user.id,
        "name": current_user.name,
        "email": current_user.email}

#Get all users'
@app.get("/users", response_model= List[UserResponse])
async def get_users(skip: int= 0, limit: int = 100, db: Session = Depends(get_db)):
    users = db.query(User).offset(skip).limit(limit).all()
    return users
    
#Get a specific user via id
@app.get("/users/{user_id}", response_model= UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code= 404, detail = "User not found")
    return {"user": user}
    
    
#Update a user's details'
@app.put("/users/{user_id}", response_model= UserResponse)
async def update_user(user_id: int, user_update: UserUpdate,  db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code= 404, detail = "User not found")
        
        #Update only slots that are provided
    update_data = user_update.model_dump(exclude_unset = True)
    for key, value in update_data.items():
        setattr(user, key, value)
        
    db.commit()
    db.refresh(user)
    return user
    
#Delete a user via id
@app.delete("/user/{user_id}", status_code = status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code= 404, detail = "User not found")
    
    db.delete(user)
    db.commit()
    return {"message": "user deleted successful"}
    
    
