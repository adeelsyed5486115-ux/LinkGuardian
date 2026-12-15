
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "cleaned_phishing_dataset.csv"
)

REPORT_DIR = PROJECT_ROOT / "reports"


def load_dataset():
    df = pd.read_csv(DATA_FILE)
    print("Dataset loaded:", df.shape)
    return df


def dataset_overview(df):
    print("\n========== DATASET OVERVIEW ==========")
    print("Shape:", df.shape)
    print("\nData Types:")
    print(df.dtypes)
    print("\nMissing Values:", df.isnull().sum().sum())
    print("\nDuplicate Rows:", df.duplicated().sum())


def target_distribution(df):
    print("\n========== TARGET DISTRIBUTION ==========")

    counts = df["label"].value_counts().sort_index()

    print("0 = Phishing")
    print("1 = Legitimate")
    print(counts)

    print("\nPercentages:")
    print(df["label"].value_counts(normalize=True).mul(100).round(2))

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    counts.plot(
        kind="bar",
        title="Phishing vs Legitimate Websites",
        xlabel="Label",
        ylabel="Number of URLs"
    )

    plt.tight_layout()
    plt.savefig(REPORT_DIR / "target_distribution.png")
    plt.close()


def numerical_summary(df):
    print("\n========== NUMERICAL SUMMARY ==========")
    print(df.describe().T)


def url_length_analysis(df):
    print("\n========== URL LENGTH ANALYSIS ==========")

    print(
        df.groupby("label")["URLLength"]
        .describe()
        .round(2)
    )

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    df.boxplot(column="URLLength", by="label")
    plt.title("URL Length by Website Class")
    plt.suptitle("")
    plt.xlabel("Label (0=Phishing, 1=Legitimate)")
    plt.ylabel("URL Length")

    plt.tight_layout()
    plt.savefig(REPORT_DIR / "url_length_analysis.png")
    plt.close()


def run_eda():
    df = load_dataset()

    dataset_overview(df)
    target_distribution(df)
    numerical_summary(df)
    url_length_analysis(df)

    print("\nEDA completed successfully!")
    print("Charts saved in reports folder.")


if __name__ == "__main__":
    run_eda()
