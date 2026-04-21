from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app import model, schemas, auth 
from app.database import get_db
from dateutil.relativedelta import relativedelta
from datetime import datetime , timedelta
import math
from typing import List
from app.routers.routerObject import calculate_emi, calculate_due_date, calculate_late_fee,generate_emi_schedule

router = APIRouter(prefix="/loans", tags=["loans"])

@router.post("/apply_loan", response_model = schemas.LoanResponse)
def apply_for_loan(loan: schemas.LoanCreate,current_user = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    user = current_user
    if user.employment_status == "UNEMPLOYED":
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail= "Unemployed users are not eligible to apply for a loan"
        )
    if user.annual_income < 25000:
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail = "User with annual income less than 25000 are not eligible to get a laon"
        )
    if user.credit_score < 700:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail= "User with credit score less than 700 are not eligible to get a loan"
        )
    if user.marital_status == "MARRIED" and (not user.spouse_name or not user.spouse_phone_number):
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail= "Married users must provide spouse name and spouse phone number to apply for a Loan to be eligible"
        )
    interest_rate = 12.0
    emi_amount = calculate_emi(loan.loan_amount, interest_rate, loan.loan_term_months)
    new_loan = model.Loan(
        user_id = user.id,
        loan_amount = loan.loan_amount,
        loan_purpose = loan.loan_purpose,
        loan_term_months = loan.loan_term_months,
        interest_rate = interest_rate,
        status = "APPROVED",
        loan_status = "ACTIVE"
    )

    db.add(new_loan)
    db.commit()
    db.refresh(new_loan)

    generate_emi_schedule(new_loan,db)

    return new_loan

@router.get("/my_loans", response_model=List[schemas.LoanResponse])
def get_my_loans(current_user = Depends(auth.get_current_user),db: Session = Depends(get_db)):
    user = current_user
    loans = db.query(model.Loan).filter(model.Loan.user_id == user.id).all()
    return loans

@router.get("/{loan_id}/emis", response_model=List[schemas.EmiResponse])
def get_emi_schedule(loan_id: int, current_user = Depends(auth.get_current_user),db:Session = Depends(get_db)):
    loan = db.query(model.Loan).filter(model.Loan.id == loan_id, model.Loan.user_id == current_user.id).first()
    if not loan:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Loan not found for the user"
        )
    emis = db.query(model.Emi).filter(model.Emi.loan_id == loan_id, model.Emi.paid == False).order_by(model.Emi.due_date).all()
    return emis