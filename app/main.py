from fastapi import FastAPI
from app.database import engine
from app import model
from app.routers import users,loans,payment
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Loan Management System")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
      "http://localhost:5173",
    "https://loan-frontend-gamma.vercel.app",
    ],
    allow_credentials =True,
    allow_methods = ["*"],
    allow_headers = ["*"],
)


model.Base.metadata.create_all(bind=engine)

app.include_router(users.router)
app.include_router(loans.router)
app.include_router(payment.router)

@app.get("/")
def read_root():
    return {"message": "The Loan Management System API is up and running!"}
