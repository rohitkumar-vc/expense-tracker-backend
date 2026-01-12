from fastapi import FastAPI
import os
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
from routers import auth, accounts, transactions, dashboard
from database import connect_to_mongo, close_mongo_connection

app = FastAPI(title="Expense Manager API")

import os
from dotenv import load_dotenv

load_dotenv()

# CORS
origins = os.getenv("FRONTEND_URL", "http://localhost:5173").split(",")


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Event Handlers
@app.on_event("startup")
async def startup_db_client():
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_mongo_connection()

# Include Routers
app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(transactions.router)
app.include_router(dashboard.router)

@app.get("/")
async def root():
    return {"message": "Expense Manager API is running"}
