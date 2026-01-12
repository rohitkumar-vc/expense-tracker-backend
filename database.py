import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "expense_manager")

class Database:
    client: AsyncIOMotorClient = None
    db = None

db = Database()

async def get_db():
    if db.client is None:
        db.client = AsyncIOMotorClient(MONGO_URI)
        db.db = db.client[DB_NAME]
    return db.db

async def connect_to_mongo():
    db.client = AsyncIOMotorClient(MONGO_URI)
    db.db = db.client[DB_NAME]
    print(f"Connected to MongoDB: {DB_NAME}")

async def close_mongo_connection():
    if db.client:
        db.client.close()
        print("MongoDB connection closed")
