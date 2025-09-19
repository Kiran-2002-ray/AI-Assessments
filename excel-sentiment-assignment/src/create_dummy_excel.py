import pandas as pd
from pathlib import Path

def create_dummy_feedback_excel():
    """
    Creates a dummy customer feedback Excel file if it doesn't already exist.
    """
    root = Path(__file__).resolve().parents[1]
    data_dir = root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    data_file = data_dir / "customer_feedback.xlsx"

    if not data_file.exists():
        feedback_rows = [
            "The product is amazing and works great!",
            "Very disappointed with the service.",
            "Good value for money.",
            "The app crashes frequently.",
            "Excellent support team.",
            "Not satisfied with the packaging.",
            "Absolutely love it, highly recommended.",
            "The delivery was delayed.",
            "Great quality, will buy again.",
            "Too expensive for what it offers.",
            "The interface is user-friendly.",
            "Bad customer experience.",
            "Super fast and efficient.",
            "The product stopped working after a week.",
            "Fantastic, exceeded my expectations!",
            "Would not recommend to anyone.",
            "Really helpful and intuitive design.",
            "Customer service was unresponsive.",
            "Perfect for my needs.",
            "Waste of money.",
            "I am amazing"
        ]

        df = pd.DataFrame({
            "CustomerID": list(range(1, len(feedback_rows) + 1)),
            "Feedback": feedback_rows
        })

        try:
            df.to_excel(data_file, index=False)
            print(f" Dummy Excel created at: {data_file}")
        except Exception as e:
            print(f" Failed to create Excel file: {e}")
    else:
        print(f"ℹ Excel already exists at: {data_file}")


if __name__ == "__main__":
    create_dummy_feedback_excel()
