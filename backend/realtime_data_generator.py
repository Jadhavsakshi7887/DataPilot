
import os
import time
import random
import uuid
import requests

from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv


# -----------------------------------
# CONFIGURATION
# -----------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

API_URL = os.getenv(
    "API_URL",
    "https://datapilot-tf8l.onrender.com"
)

MIN_INTERVAL = 1
MAX_INTERVAL = 3

PRODUCTS = {
    "Laptop": (45000, 85000),
    "Smartphone": (12000, 55000),
    "Headphones": (1000, 8000),
    "Smartwatch": (2500, 15000),
    "Keyboard": (700, 5000),
    "Monitor": (8000, 25000),
    "Mouse": (300, 2500)
}

CITIES = [
    "Pune",
    "Mumbai",
    "Bangalore",
    "Delhi",
    "Hyderabad",
    "Chennai",
    "Kolkata"
]

PAYMENT_METHODS = [
    "UPI",
    "Credit Card",
    "Debit Card",
    "Net Banking",
    "Cash on Delivery"
]

STATUSES = [
    "Completed",
    "Completed",
    "Completed",
    "Pending",
    "Cancelled"
]


# -----------------------------------
# GENERATE TRANSACTION
# -----------------------------------

def generate_transaction():

    product = random.choice(list(PRODUCTS.keys()))

    min_price, max_price = PRODUCTS[product]

    quantity = random.randint(1, 3)

    unit_price = random.randint(
        min_price,
        max_price
    )

    return {
        "transaction_id": str(uuid.uuid4()),

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "customer_id": (
            f"CUST-{random.randint(1000, 9999)}"
        ),

        "product": product,

        "quantity": quantity,

        "unit_price": unit_price,

        "total_amount": quantity * unit_price,

        "city": random.choice(CITIES),

        "payment_method": random.choice(
            PAYMENT_METHODS
        ),

        "status": random.choice(STATUSES)
    }


# -----------------------------------
# SEND TO FASTAPI
# -----------------------------------

def send_transaction(transaction):

    try:

        response = requests.post(
            f"{API_URL}/transactions",
            json=transaction,
            timeout=5
        )

        response.raise_for_status()

        return True

    except requests.RequestException as error:

        print(f"API Error: {error}")

        return False


# -----------------------------------
# START LIVE GENERATOR
# -----------------------------------

def start_data_stream():

    print("\n===================================")
    print("       DATAPILOT AI")
    print("   REAL-TIME DATA GENERATOR")
    print("===================================\n")

    print(f"Sending transactions to: {API_URL}")
    print("Press CTRL+C to stop.\n")

    successful = 0
    failed = 0

    try:

        while True:

            transaction = generate_transaction()

            if send_transaction(transaction):

                successful += 1

                print(
                    f"[SENT] {transaction['transaction_id'][:8]} | "
                    f"{transaction['product']} | "
                    f"Rs.{transaction['total_amount']} | "
                    f"{transaction['status']}"
                )

            else:

                failed += 1

            time.sleep(
                random.uniform(
                    MIN_INTERVAL,
                    MAX_INTERVAL
                )
            )

    except KeyboardInterrupt:

        print("\nGenerator stopped.")

        print(f"Successful transactions: {successful}")
        print(f"Failed transactions: {failed}")


# -----------------------------------
# ENTRY POINT
# -----------------------------------

if __name__ == "__main__":
    start_data_stream()
