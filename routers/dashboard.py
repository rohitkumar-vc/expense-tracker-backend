from fastapi import APIRouter, Depends, HTTPException, status
from database import get_db
from models import User, AccountType, TransactionType
from auth import get_current_user
from datetime import datetime

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/stats")
async def get_dashboard_stats(current_user: str = Depends(get_current_user), db=Depends(get_db)):
    user = await db.users.find_one({"username": current_user})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user_id = str(user["_id"])

    # 1. Net Worth Calculation
    accounts = await db.accounts.find({"user_id": user_id}).to_list(100)
    total_bank_balance = sum(acc.get("balance", 0) for acc in accounts if acc["type"] == AccountType.BANK)
    total_cc_debt = sum(acc.get("current_debt", 0) for acc in accounts if acc["type"] == AccountType.CREDIT_CARD)
    net_worth = total_bank_balance - total_cc_debt

    # 2. Monthly Summary (Income vs Expense)
    now = datetime.utcnow()
    start_of_month = datetime(now.year, now.month, 1)
    
    pipeline = [
        {
            "$match": {
                "user_id": user_id,
                "date": {"$gte": start_of_month},
                "type": {"$in": [TransactionType.INCOME, TransactionType.EXPENSE]}
            }
        },
        {
            "$group": {
                "_id": "$type",
                "total": {"$sum": "$amount"}
            }
        }
    ]
    
    monthly_stats = await db.transactions.aggregate(pipeline).to_list(None)
    
    monthly_income = 0
    monthly_expense = 0
    
    for stat in monthly_stats:
        if stat["_id"] == TransactionType.INCOME:
            monthly_income = stat["total"]
        elif stat["_id"] == TransactionType.EXPENSE:
            monthly_expense = stat["total"]

    # 3. Recent Transactions (Top 5)
    recent_transactions = await db.transactions.find({"user_id": user_id})\
        .sort("date", -1)\
        .limit(5)\
        .to_list(5)
    
    # Format transactions for UI
    formatted_transactions = []
    for txn in recent_transactions:
        formatted_transactions.append({
            "id": str(txn["_id"]),
            "description": txn.get("description"),
            "amount": txn["amount"],
            "type": txn["type"],
            "category": txn["category"],
            "date": txn["date"]
        })

    return {
        "net_worth": net_worth,
        "assets": total_bank_balance,
        "liabilities": total_cc_debt,
        "monthly_income": monthly_income,
        "monthly_expense": monthly_expense,
        "recent_transactions": formatted_transactions
    }
