from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from datetime import datetime
from database import get_db
from models import Transaction, TransactionCreate, User, Account, TransactionType, AccountType
from auth import get_current_user
from bson import ObjectId

router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.get("/", response_model=List[Transaction])
async def get_transactions(
    skip: int = 0, 
    limit: int = 20, 
    current_user: str = Depends(get_current_user), 
    db=Depends(get_db)
):
    user = await db.users.find_one({"username": current_user})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    transactions = await db.transactions.find({"user_id": str(user["_id"])})\
        .sort("date", -1)\
        .skip(skip)\
        .limit(limit)\
        .to_list(limit)
    return transactions

@router.post("/", response_model=Transaction)
async def create_transaction(
    transaction: TransactionCreate, 
    current_user: str = Depends(get_current_user), 
    db=Depends(get_db)
):
    user = await db.users.find_one({"username": current_user})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_id = str(user["_id"])
    
    # Verify Account
    account = await db.accounts.find_one({"_id": ObjectId(transaction.account_id), "user_id": user_id})
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # Business Logic
    if transaction.type == TransactionType.INCOME:
        # Increase Bank Balance
        if account["type"] == AccountType.BANK:
            new_balance = account.get("balance", 0) + transaction.amount
            await db.accounts.update_one(
                {"_id": ObjectId(transaction.account_id)},
                {"$set": {"balance": new_balance}}
            )
        elif account["type"] == AccountType.CREDIT_CARD:
            # Income to CC is usually a refund or payment, treat as reducing debt
             new_debt = max(0, account.get("current_debt", 0) - transaction.amount)
             await db.accounts.update_one(
                {"_id": ObjectId(transaction.account_id)},
                {"$set": {"current_debt": new_debt}}
            )

    elif transaction.type == TransactionType.EXPENSE:
        if account["type"] == AccountType.BANK:
            # Decrease Balance
            new_balance = account.get("balance", 0) - transaction.amount
            await db.accounts.update_one(
                {"_id": ObjectId(transaction.account_id)},
                {"$set": {"balance": new_balance}}
            )
        elif account["type"] == AccountType.CREDIT_CARD:
            # Increase Outstanding
            new_debt = account.get("current_debt", 0) + transaction.amount
            await db.accounts.update_one(
                {"_id": ObjectId(transaction.account_id)},
                {"$set": {"current_debt": new_debt}}
            )

    elif transaction.type == TransactionType.TRANSFER:
        if not transaction.related_account_id:
             raise HTTPException(status_code=400, detail="Related account required for transfer")
        
        related_account = await db.accounts.find_one({"_id": ObjectId(transaction.related_account_id), "user_id": user_id})
        if not related_account:
            raise HTTPException(status_code=404, detail="Related account not found")

        # Logic: From Account (transaction.account_id) -> To Account (transaction.related_account_id)
        
        # 1. Handle Source (From)
        if account["type"] == AccountType.BANK:
             # Money leaving bank
             await db.accounts.update_one(
                {"_id": ObjectId(transaction.account_id)},
                {"$inc": {"balance": -transaction.amount}}
            )
        # Note: Transfer FROM CC is basically a Cash Advance (Expense), handled similarly if supported. 
        # Requirement mainly focuses on Bill Payment (Bank -> CC).

        # 2. Handle Destination (To)
        if related_account["type"] == AccountType.CREDIT_CARD:
            # Paying off CC debt
            await db.accounts.update_one(
                {"_id": ObjectId(transaction.related_account_id)},
                {"$inc": {"current_debt": -transaction.amount}}
            )
        elif related_account["type"] == AccountType.BANK:
            # Transfer to another bank
            await db.accounts.update_one(
                {"_id": ObjectId(transaction.related_account_id)},
                {"$inc": {"balance": transaction.amount}}
            )

    # Save Transaction
    new_transaction = Transaction(**transaction.dict(), user_id=user_id)
    result = await db.transactions.insert_one(new_transaction.dict(by_alias=True))
    new_transaction.id = result.inserted_id
    
    return new_transaction
