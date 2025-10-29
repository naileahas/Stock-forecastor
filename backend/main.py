from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import stocks
from app.routes import portfolio
from dotenv import load_dotenv
import os

load_dotenv()  

fred_key = os.getenv("FRED_API_KEY")
db_url = os.getenv("DATABASE_URL")


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["POST, GET", "OPTIONS"],
    allow_headers=["*"],
)


app.include_router(stocks.router)
app.include_router(portfolio.router)

