from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from enum import Enum as PyEnum

class MaritalStatus(str, PyEnum):
    SINGLE = "SINGLE"
    MARRIED = "MARRIED"
    DIVORCED = "DIVORCED"
    WIDOWED = "WIDOWED"

class EmploymentStatus(str, PyEnum):
    EMPLOYED = "EMPLOYED"
    UNEMPLOYED = "UNEMPLOYED"
    SELF_EMPLOYED = "SELF_EMPLOYED"

class LoanApprovalStatus(str, PyEnum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class LoanStatus(str, PyEnum):
    ACTIVE = "ACTIVE"
    CLOSED = "CLOSED"
    DEFAULTED = "DEFAULTED"
    ARCHIVED = "ARCHIVED"


class UserCreate(BaseModel):
    customer_name: str
    email: EmailStr
    phone_number: str
    password: str
    marital_status: MaritalStatus
    spouse_name: Optional[str] = None
    spouse_phone_number: Optional[str] = None
    employment_status: EmploymentStatus
    annual_income:float
    credit_score: int

class UserResponse(BaseModel):
    id: int
    user_identity:Optional[str] = None
    customer_name:str
    email: str
    phone_number: str
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
class TokenData(BaseModel):
    email: Optional[str]= None

################Loan Schemas###############
class LoanCreate(BaseModel):
    loan_amount: float
    loan_term_months: int
    loan_purpose: str

class LoanResponse(BaseModel):
    id: int
    user_id: int
    loan_amount : float
    loan_term_months: int
    loan_purpose: str
    interest_rate: float
    status: LoanApprovalStatus
    created_at: datetime
    loan_status: LoanStatus

    class Config:
        from_attributes = True

################EMI Schemas###############
class EmiResponse(BaseModel):
    id: int
    loan_id: int
    emi_amount: float
    due_date: datetime
    paid: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True  

################Payment Schemas###############
class PaymentCreate(BaseModel):
    emi_id: int




class PaymentResponse(BaseModel):
    id: int
    emi_id: int
    payment_amount: float
    payment_date: datetime
    is_payment_late: bool
    late_fee: float
    payment_successful: bool

    class Config:
        from_attributes = True

##########User Update Schema#################################
class UserUpdate(BaseModel):
    customer_name: Optional[str] = None
    phone_number: Optional[str] = None
    marital_status: Optional[MaritalStatus] = None
    spouse_name: Optional[str] = None
    spouse_phone_number: Optional[str] = None
    employment_status: Optional[EmploymentStatus] = None
    annual_income:Optional[float] = None
    credit_score: Optional[int] = None
     
