from dateutil.relativedelta import relativedelta
from datetime import datetime
from app import model
from app.database import get_db
from sqlalchemy.orm import Session


def calculate_emi(principal, annual_interest_rate, loan_term_months):
    monthly_interest_rate = annual_interest_rate/12/100
    emi = (principal * monthly_interest_rate * (1+monthly_interest_rate)**loan_term_months) / ((1+monthly_interest_rate)**loan_term_months - 1)
    return round(emi,2)

def calculate_due_date(start_date,months):
    return start_date + relativedelta(months=months)

def calculate_late_fee(due_date,payment_date, emi_amount):
    if payment_date > due_date:
        days_late = (payment_date - due_date).days
        late_fee = days_late * 0.05 * emi_amount
        return round(late_fee,2)
    return 0.0
    
def generate_emi_schedule(loan,db):
    emi_amount = calculate_emi(loan.loan_amount, loan.interest_rate,loan.loan_term_months)
    start_date = datetime.now()
    for month in range(1, loan.loan_term_months+ 1):
        due_date = calculate_due_date(start_date,month)
        new_emi = model.Emi(
            loan_id = loan.id,
            emi_amount = emi_amount,
            due_date = due_date,
            paid = False
        )
        db.add(new_emi)
    db.commit()
       
