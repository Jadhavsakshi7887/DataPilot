
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import (
    Column, String, Integer, DateTime,
    func, case
)
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.database import Base, engine, get_db


# -----------------------------------
# DATABASE MODEL
# -----------------------------------

class Transaction(Base):

    __tablename__ = "realtime_transactions"

    transaction_id = Column(
        String,
        primary_key=True,
        index=True
    )

    timestamp = Column(
        DateTime(timezone=True),
        nullable=False
    )

    customer_id = Column(String, nullable=False)
    product = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Integer, nullable=False)
    total_amount = Column(Integer, nullable=False)
    city = Column(String, nullable=False)
    payment_method = Column(String, nullable=False)
    status = Column(String, nullable=False)


# -----------------------------------
# REQUEST SCHEMA
# -----------------------------------

class TransactionInput(BaseModel):

    transaction_id: str
    timestamp: datetime

    customer_id: str
    product: str

    quantity: int = Field(gt=0)
    unit_price: int = Field(ge=0)
    total_amount: int = Field(ge=0)

    city: str
    payment_method: str

    status: Literal[
        "Completed",
        "Pending",
        "Cancelled"
    ]


# -----------------------------------
# RESPONSE SCHEMA
# -----------------------------------

class TransactionResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    transaction_id: str
    timestamp: datetime
    customer_id: str
    product: str
    quantity: int
    unit_price: int
    total_amount: int
    city: str
    payment_method: str
    status: str


# -----------------------------------
# APP INITIALIZATION
# -----------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    print("PostgreSQL connected. Tables initialized.")
    yield


app = FastAPI(
    title="DataPilot AI - Real-Time API",
    description="Real-time business transaction monitoring",
    version="1.0.0",
    lifespan=lifespan
)


# -----------------------------------
# HEALTH CHECK
# -----------------------------------

@app.get("/")
def home():
    return {
        "message": "DataPilot AI Real-Time API is running",
        "database": "PostgreSQL"
    }


# -----------------------------------
# RECEIVE TRANSACTIONS
# -----------------------------------

@app.post(
    "/transactions",
    response_model=TransactionResponse
)
def receive_transaction(
    data: TransactionInput,
    db: Session = Depends(get_db)
):

    if data.total_amount != data.quantity * data.unit_price:
        raise HTTPException(
            status_code=422,
            detail="Total amount must equal quantity × unit price"
        )

    transaction_data = data.model_dump()

    if transaction_data["timestamp"].tzinfo is None:
        transaction_data["timestamp"] = (
            transaction_data["timestamp"].replace(
                tzinfo=timezone.utc
            )
        )

    transaction = Transaction(**transaction_data)

    db.add(transaction)

    try:
        db.commit()
        db.refresh(transaction)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Transaction already exists"
        )

    return transaction


# -----------------------------------
# GET LATEST TRANSACTIONS
# -----------------------------------

@app.get(
    "/transactions/latest",
    response_model=list[TransactionResponse]
)
def latest_transactions(
    limit: int = 20,
    db: Session = Depends(get_db)
):

    limit = max(1, min(limit, 500))

    transactions = (
        db.query(Transaction)
        .order_by(Transaction.timestamp.desc())
        .limit(limit)
        .all()
    )

    return transactions


# -----------------------------------
# LIVE BUSINESS METRICS
# -----------------------------------

@app.get("/metrics")
def get_metrics(db: Session = Depends(get_db)):

    result = db.query(
        func.count(Transaction.transaction_id).label("total_orders"),

        func.coalesce(
            func.sum(
                case(
                    (Transaction.status == "Completed",
                     Transaction.total_amount),
                    else_=0
                )
            ), 0
        ).label("total_revenue"),

        func.sum(
            case(
                (Transaction.status == "Completed", 1),
                else_=0
            )
        ).label("completed_orders"),

        func.sum(
            case(
                (Transaction.status == "Pending", 1),
                else_=0
            )
        ).label("pending_orders"),

        func.sum(
            case(
                (Transaction.status == "Cancelled", 1),
                else_=0
            )
        ).label("cancelled_orders")

    ).one()

    return {
        "total_orders": result.total_orders or 0,
        "total_revenue": result.total_revenue or 0,
        "completed_orders": result.completed_orders or 0,
        "pending_orders": result.pending_orders or 0,
        "cancelled_orders": result.cancelled_orders or 0
    }
