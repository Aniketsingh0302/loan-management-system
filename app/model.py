from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.orm import relationship 
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    user_identity = Column(String, unique=True, index=True)
    customer_name = Column(String,nullable = False)
    email = Column(String, unique=True)
    phone_number = Column(String,unique=True,nullable=False,index=True)
    password = Column(String,nullable=False)
    marital_status = Column(Enum("SINGLE","MARRIED","DIVORCED","WIDOWED",name="maritial_status"),nullable = False)
    spouse_name = Column(String,nullable=True)
    spouse_phone_number = Column(String,nullable=True)
    employment_status = Column(Enum("EMPLOYED","UNEMPLOYED","SELF_EMPLOYED",name="employment_status"),nullable=False)
    annual_income = Column(Float,nullable=False)
    credit_score = Column(Integer,nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    loans = relationship("Loan",back_populates="user",cascade="all,delete-orphan")

class Loan(Base):
    __tablename__ = "loans"
    id = Column(Integer,primary_key=True,index = True)
    user_id = Column(Integer,ForeignKey("users.id",ondelete="CASCADE"),nullable=False)
    loan_amount = Column(Float,nullable=False)
    loan_purpose = Column(String,nullable=False)
    loan_term_months = Column(Integer,nullable=False)
    interest_rate = Column(Float,nullable=False)
    status = Column(Enum("PENDING","APPROVED","REJECTED",name="loan_approved_status"),default="PENDING",nullable=False,index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    loan_status = Column(Enum("ACTIVE","CLOSED","DEFAULTED","ARCHIVED",name="loan_status"),default="ACTIVE",nullable=False,index=True)

    user = relationship("User",back_populates="loans",passive_deletes=True)
    emis = relationship("Emi", back_populates="loan",cascade="all,delete-orphan")

class Emi(Base):
    __tablename__ = "emis"
    id = Column(Integer,primary_key=True,index=True)
    loan_id = Column(Integer,ForeignKey("loans.id",ondelete="CASCADE"),nullable=False)
    emi_amount = Column(Float,nullable=False)
    due_date = Column(DateTime,nullable=False)
    paid = Column(Boolean,default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    loan = relationship("Loan", back_populates="emis",passive_deletes=True)
    payments = relationship("Payment", back_populates="emis",cascade="all,delete-orphan")

class Payment(Base):
    __tablename__ = "payments"
    id = Column(Integer,primary_key=True,index =True)
    emi_id = Column(Integer,ForeignKey("emis.id",ondelete="CASCADE"),nullable=False)
    payment_amount = Column(Float,nullable=False)
    payment_date = Column(DateTime(timezone=True), server_default=func.now())
    is_payment_late = Column(Boolean,default=False)
    late_fee = Column(Float,default=0.0)
    payment_successful = Column(Boolean,default=False)

    emis = relationship("Emi", back_populates="payments",passive_deletes=True)