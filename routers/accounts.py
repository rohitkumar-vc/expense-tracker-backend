from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from database import get_db
from models import Account, AccountCreate, AccountUpdate, User
from auth import get_current_user
from bson import ObjectId

router = APIRouter(prefix="/accounts", tags=["Accounts"])

@router.get("/", response_model=List[Account])
async def get_accounts(current_user: str = Depends(get_current_user), db=Depends(get_db)):
    user = await db.users.find_one({"username": current_user})
    if not user:
         raise HTTPException(status_code=404, detail="User not found")
    
    accounts = await db.accounts.find({"user_id": str(user["_id"])}).to_list(100)
    return accounts

@router.post("/", response_model=Account)
async def create_account(account: AccountCreate, current_user: str = Depends(get_current_user), db=Depends(get_db)):
    user = await db.users.find_one({"username": current_user})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    new_account = Account(**account.dict(), user_id=str(user["_id"]))
    result = await db.accounts.insert_one(new_account.dict(by_alias=True))
    new_account.id = result.inserted_id
    return new_account

@router.delete("/{account_id}")
async def delete_account(account_id: str, current_user: str = Depends(get_current_user), db=Depends(get_db)):
    user = await db.users.find_one({"username": current_user})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    result = await db.accounts.delete_one({"_id": ObjectId(account_id), "user_id": str(user["_id"])})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Account not found")
    return {"detail": "Account deleted"}
