from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app import model, schemas, auth
from app.database import get_db
from typing import List
from datetime import datetime
from app.routers.routerObject import calculate_late_fee

router = APIRouter(prefix="/payments", tags=["payments"])
@router.post("/make_payment", response_model=schemas.PaymentResponse)
def make_payment(payment: schemas.PaymentCreate, current_user = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    user = current_user
    now = datetime.utcnow()
    emi = db.query(model.Emi).filter(model.Emi.id == payment.emi_id,model.Loan.user_id == user.id).first()
    if not emi:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail= "EMI not found for the loan"
        )
    if emi.paid:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail= "EMI is already Paid"
        )
    loan = db.query(model.Loan).filter(model.Loan.id == emi.loan_id,model.Loan.user_id == user.id).first()
    if not loan:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail= "Loan not found for the user"
        )
    is_payment_late = now> emi.due_date.replace(tzinfo=None)
    late_fee = calculate_late_fee(emi.due_date.replace(tzinfo=None), now,emi.emi_amount)
    new_payment = model.Payment(
        emi_id = payment.emi_id,
        payment_amount = emi.emi_amount + late_fee,
        is_payment_late = is_payment_late,
        late_fee = late_fee,
        payment_successful = True
    )
    emi.paid = True
    db.add(new_payment)
   
    remaining_emis = db.query(model.Emi).filter(model.Emi.loan_id == loan.id, model.Emi.paid == False).count()
    if remaining_emis == 0:
        loan.loan_status = "CLOSED"
    db.commit()
    db.refresh(new_payment)
    return new_payment

@router.get("/payment_history", response_model = List[schemas.PaymentResponse])
def payment_history(current_user = Depends(auth.get_current_user), db:Session = Depends(get_db)):
    user = current_user
    payments = db.query(model.Payment).join(model.Emi).join(model.Loan).filter(model.Loan.user_id == user.id).all()
    return payments