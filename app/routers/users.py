from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from app import model, schemas, auth 
from app.database import get_db
import uuid

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/register", response_model=schemas.UserResponse)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(model.User).filter((model.User.email == user.email)).first()
    if existing_user:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail ="Email already registered"
        )
    hashed_password = auth.hash_password(user.password)
    new_user = model.User(
        user_identity = f"user_{user.customer_name.lower()}_{str(uuid.uuid4())[:4]}",
        customer_name = user.customer_name,
        email = user.email,
        phone_number = user.phone_number,
        password = hashed_password,
        marital_status = user.marital_status,
        spouse_name = user.spouse_name,
        spouse_phone_number = user.spouse_phone_number,
        employment_status = user.employment_status,
        annual_income = user.annual_income,
        credit_score = user.credit_score
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

### LOGIN ENDPOINT
@router.post("/login", response_model = schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(),db: Session = Depends(get_db)):
    email = form_data.username
    password = form_data.password
    user = db.query(model.User).filter(model.User.email == email).first()
    if not user or not auth.verify_password(password, user.password):
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail = "Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type":"bearer"}

@router.get("/me", response_model = schemas.UserResponse)
def fetch_current_user(current_user = Depends(auth.get_current_user)):
    return current_user

@router.patch("/update-user-details", response_model = schemas.UserResponse)
def update_user_details(user_update: schemas.UserUpdate, current_user = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    user = db.query(model.User).filter(model.User.id == current_user.id).first()
    if not user:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "User not found"
        )
    update_data = user_update.dict(exclude_unset = True)
    for key, value in update_data.items():
        setattr(user,key,value)
    db.commit()
    db.refresh(user)
    return user


