import os
import logging
from datetime import datetime

os.makedirs("logs", exist_ok=True)
# Configure logging
logging.basicConfig(
    filename="logs/payment_app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def process_payment(scenario):

    logger.info("New payment request received")

    try:

        if scenario == "success":
            logger.info("Payment processed successfully")
            return {
                "status_code": 200,
                "message": "Payment successful"
            }

        elif scenario == "database_failure":
            raise ConnectionError("Database connection failed")

        elif scenario == "missing_config":
            raise ValueError("Database configuration is missing")

        elif scenario == "unexpected_error":
            raise RuntimeError("Unexpected payment processing error")

        else:
            return {
                "status_code": 400,
                "message": "Invalid scenario"
            }

    except Exception as error:

        logger.exception("Payment processing failed")

        return {
            "status_code": 500,
            "message": str(error)
        }


if __name__ == "__main__":

    print("AI Production Incident Commander")
    print("--------------------------------")

    print("1. Success")
    print("2. Database Failure")
    print("3. Missing Configuration")
    print("4. Unexpected Error")

    choice = input("Choose a scenario (1-4): ")

    scenarios = {
        "1": "success",
        "2": "database_failure",
        "3": "missing_config",
        "4": "unexpected_error"
    }

    scenario = scenarios.get(choice, "invalid")

    result = process_payment(scenario)

    print("\nPayment Result:")
    print(result)
