# Expense Manager - Backend

This is the backend service for the Expense Manager application, built with **FastAPI** and **MongoDB**. It handles user authentication, account management, transaction processing, and dashboard aggregations.

## 🛠️ Technology Stack
- **Framework**: FastAPI (Python) - High performance, easy to learn, fast to code, ready for production.
- **Database**: MongoDB (Async via `motor` driver) - NoSQL database for flexible data modeling.
- **Authentication**: JWT (JSON Web Tokens) & Passlib (Bcrypt hashing).
- **Validation**: Pydantic v2.

## 📂 Project Structure
```
backend/
├── routers/
│   ├── auth.py         # Login, Register, Token generation
│   ├── accounts.py     # Bank/Credit Card management
│   ├── transactions.py # Expense/Income/Transfer logic
│   └── dashboard.py    # Aggregated stats for UI
├── auth.py             # Security utilities (Hash, Verify, JWT)
├── database.py         # MongoDB connection handler
├── models.py           # Database schemas & Pydantic models
├── main.py             # App entry point & CORS config
└── requirements.txt    # Python dependencies
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- MongoDB running locally on port `27017`

### Installation
1.  Navigate to the backend directory:
    ```bash
    cd backend
    ```
2.  Create a virtual environment (optional but recommended):
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```
3.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
4.  Configure Environment:
    - Copy `.env.example` to `.env` (check default values).

### Running the Server
```bash
uvicorn main:app --reload
```
The API will be available at `http://localhost:8000`.
Access **Swagger UI** documentation at `http://localhost:8000/docs`.

## 🔄 Data Flow & Architecture

### 1. Authentication Flow
- **Registration**: User submits details -> Password hashed (bcrypt) -> Stored in `users` collection.
- **Login**: User submits credentials -> Hash comparison -> JWT Token generated (valid for 30m or 15 days).
- **Protection**: Secured endpoints rely on `get_current_user` dependency which validates the `Authorization: Bearer <token>` header.

### 2. Transaction Logic (`routers/transactions.py`)
The system enforces business logic when transactions occur to keep account balances in sync:
- **Income**:
    - Adds amount to Bank Balance.
    - reduces Credit Card Debt (treated as payment/refund).
- **Expense**:
    - Deducts from Bank Balance.
    - Adds to Credit Card Debt.
- **Transfer**:
    - Atomically updates distinct accounts (Decrement Source, Increment Destination).

### 3. Dashboard Aggregation (`routers/dashboard.py`)
instead of multiple frontend calls, the `/stats` endpoint uses MongoDB Aggregation Pipelines to calculate:
- Net Worth (Assets - Liabilities).
- Monthly Income vs Expense totals.
- Recent 5 transactions.

## 🧪 Default Users
Run the seeder script to create initial users:
```bash
python create_users.py
```
- **Admin**: `adminManger` / `adminManager`
- **User**: `userTest` / `userTest`
