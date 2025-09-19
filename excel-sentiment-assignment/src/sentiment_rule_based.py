import pandas as pd
from pathlib import Path

def analyze_sentiment(text: str) -> str:
    """
    Simple sentiment classifier based on presence of positive and negative keywords.
    Returns one of 'Positive', 'Negative', or 'Neutral'.
    """
    positive_words = [
        "amazing", "good", "excellent", "love", "great", "fantastic", "perfect",
        "helpful", "user-friendly", "fast", "efficient", "quality", "recommended"
    ]
    negative_words = [
        "disappointed", "crashes", "not satisfied", "delayed", "expensive", "bad",
        "unresponsive", "waste", "stopped", "would not recommend"
    ]

    if not isinstance(text, str) or not text.strip():
        # Empty or invalid feedback is Neutral by default
        return "Neutral"

    t = text.lower()
    pos_score = sum(1 for w in positive_words if w in t)
    neg_score = sum(1 for w in negative_words if w in t)

    if pos_score > neg_score:
        return "Positive"
    elif neg_score > pos_score:
        return "Negative"
    else:
        return "Neutral"


def perform_sentiment_analysis():
    """
    Loads customer feedback Excel, adds a Sentiment column based on feedback text,
    and saves the updated data to a new Excel file.
    Includes error handling for missing files and columns.
    """
    root = Path(__file__).resolve().parents[1]
    data_file = root / "data" / "customer_feedback.xlsx"
    out_dir = root / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "customer_feedback_with_sentiment.xlsx"

    # Load Excel with error handling
    try:
        df = pd.read_excel(data_file)
    except FileNotFoundError:
        print(f" Input file not found: {data_file}")
        return
    except Exception as e:
        print(f" Error reading Excel file: {e}")
        return

    # Check if required column exists
    if "Feedback" not in df.columns:
        print(" 'Feedback' column not found in Excel!")
        return

    # Fill missing values with empty strings
    df["Feedback"] = df["Feedback"].fillna("")

    # Calculate sentiment for each feedback row
    df["Sentiment"] = df["Feedback"].apply(analyze_sentiment)

    # Show a sample of the results
    print("\n Sentiment Analysis Result (first 20 rows):\n")
    print(df.head(20))

    # Save updated DataFrame to Excel with error handling
    try:
        df.to_excel(out_file, index=False)
        print(f"\n Updated file saved at: {out_file}")
    except Exception as e:
        print(f" Failed to save updated Excel: {e}")


if __name__ == "__main__":
    perform_sentiment_analysis()
