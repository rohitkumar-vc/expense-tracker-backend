import asyncio
from database import connect_to_mongo, close_mongo_connection, get_db
from models import User, UserCreate, UserInDB, UserRole
from auth import get_password_hash

async def create_users():
    await connect_to_mongo()
    db = await get_db()
    
    users_to_create = [
        {
            "username": "adminManger",
            "email": "admin@example.com",
            "password": "adminManager",
            "role": UserRole.ADMIN
        },
        {
            "username": "userTest",
            "email": "user@test.com",
            "password": "userTest",
            "role": UserRole.USER
        }
    ]

    for user_data in users_to_create:
        existing_user = await db.users.find_one({"username": user_data["username"]})
        if existing_user:
            print(f"User '{user_data['username']}' already exists.")
            continue

        hashed_password = get_password_hash(user_data["password"])
        
        # Create UserInDB object to handle ID and Dates
        user_in_db = UserInDB(
            username=user_data["username"],
            email=user_data["email"],
            role=user_data["role"],
            password_hash=hashed_password
        )
        
        await db.users.insert_one(user_in_db.model_dump(by_alias=True))
        print(f"User '{user_data['username']}' created successfully.")

    await close_mongo_connection()

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(create_users())
