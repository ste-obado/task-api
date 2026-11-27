#ROUTES-------------------------------------
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models import User
from schema import user,user_login
from database import get_db
from auth import password_hash,password_verify,access_token
from fastapi.security import OAuth2PasswordRequestForm
router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/")
def root():
   return {"message": "ready to roll!"}

#user registartion
@router.post("/register")
def register_user(new_user:user,db:Session = Depends(get_db)):
   #check if user exists
    existing_user=db.query(User).filter(User.email==new_user.email).first()
    if existing_user:
        raise HTTPException(status_code=400,detail="User already exists")
    print("Password:", new_user.password)
    print("Length:", len(new_user.password))
    print("Type:", type(new_user.password))
    #create new user
    password=password_hash(new_user.password)
    db_new_user= User(username=new_user.username,email=new_user.email,password=password)
  
    db.add(db_new_user)
    db.commit()
    db.refresh(db_new_user)
    return db_new_user

#user_login
#@app.post("/login")
#def login_user(user:user_login,db:Session = Depends(get_db)):


@router.post("/login")
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        User.email == form_data.username
    ).first()

    if not existing_user:
        raise HTTPException(
            status_code=400,
            detail="Invalid email or password"
        )

    if not password_verify(form_data.password, existing_user.password):
        raise HTTPException(
            status_code=400,
            detail="Invalid email or password"
        )

    token_data = {"sub": str(existing_user.id)}
    token = access_token(token_data)

    return {
        "access_token": token,
        "token_type": "bearer"
    }


    #check if user exists
    #existing_user=db.query(User).filter(User.email==user.email).first()
    #if not existing_user:
        #raise HTTPException(status_code=400,detail="Invalid email or password")

    #verify password to match the existing user password
    #if not password_verify(user.password,existing_user.password):
        #raise HTTPException(status_code=400,detail="Invalid email or password")

    #create access token
    #token_data={"sub":existing_user.id}
    #token=access_token(token_data)
    #return {"access_token":token,"token_type":"bearer"}
