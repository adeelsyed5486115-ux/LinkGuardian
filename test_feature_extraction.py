
import pandas as pd

from ml_engine.feature_engineering.url_features import (
    extract_url_features
)

RAW_FILE = (
    "data/raw/PhiUSIIL Phishing URL Dataset/"
    "PhiUSIIL_Phishing_URL_Dataset.csv"
)

df = pd.read_csv(RAW_FILE)

samples = df.sample(5, random_state=42)

feature_columns = [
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
    "IsHTTPS"
]

for index, sample in samples.iterrows():

    print("\n" + "=" * 65)
    print("URL:", sample["URL"])

    extracted = extract_url_features(sample["URL"])

    comparison = pd.DataFrame({
        "Dataset": [sample[col] for col in feature_columns],
        "Extractor": [extracted[col] for col in feature_columns]
    }, index=feature_columns)

    comparison["Match"] = (
        comparison["Dataset"].round(6)
        == comparison["Extractor"].round(6)
    )

    print(comparison)

    print(
        "\nMatching:",
        comparison["Match"].sum(),
        "/",
        len(feature_columns)
    )

print("\nFive URL comparison completed!")
