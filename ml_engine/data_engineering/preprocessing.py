
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "PhiUSIIL Phishing URL Dataset"
    / "PhiUSIIL_Phishing_URL_Dataset.csv"
)

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def load_raw_data():
    print("Loading raw dataset...")
    df = pd.read_csv(RAW_FILE)
    print("Dataset loaded:", df.shape)
    return df


def clean_dataset(df):
    print("\nStarting data cleaning...")

    # Keep only URL-based features and target
    selected_columns = [
        "URL",
        "URLLength",
        "DomainLength",
        "IsDomainIP",
        "NoOfSubDomain",
        "HasObfuscation",
        "NoOfObfuscatedChar",
        "ObfuscationRatio",
        "NoOfLettersInURL",
        "LetterRatioInURL",
        "NoOfDegitsInURL",
        "DegitRatioInURL",
        "NoOfEqualsInURL",
        "NoOfQMarkInURL",
        "NoOfAmpersandInURL",
        "NoOfOtherSpecialCharsInURL",
        "SpacialCharRatioInURL",
        "IsHTTPS",
        "label"
    ]

    df = df[selected_columns].copy()

    print("Original records:", len(df))

    # Remove duplicate URLs
    df = df.drop_duplicates(subset=["URL"], keep="first")

    print("After removing duplicate URLs:", len(df))

    # Remove missing values
    df = df.dropna()

    print("After removing missing values:", len(df))

    print("Final dataset shape:", df.shape)

    return df


def save_processed_data(df):
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    output_path = PROCESSED_DIR / "cleaned_phishing_dataset.csv"

    df.to_csv(output_path, index=False)

    print("\nProcessed dataset saved at:")
    print(output_path)


if __name__ == "__main__":
    raw_df = load_raw_data()
    cleaned_df = clean_dataset(raw_df)
    save_processed_data(cleaned_df)
