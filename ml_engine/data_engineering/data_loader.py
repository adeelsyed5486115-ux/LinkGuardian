
from pathlib import Path
import requests
import time

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

ZIP_URL = (
    "https://archive.ics.uci.edu/static/public/967/"
    "phiusiil%2Bphishing%2Burl%2Bdataset.zip"
)

def download_dataset():

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = RAW_DATA_DIR / "phiusiil_dataset.zip"

    for attempt in range(1, 8):

        downloaded = zip_path.stat().st_size if zip_path.exists() else 0

        headers = {
            "Accept-Encoding": "identity",
            "User-Agent": "Mozilla/5.0"
        }

        if downloaded > 0:
            headers["Range"] = f"bytes={downloaded}-"

        print(f"\nAttempt {attempt}/7")
        print(f"Existing data: {downloaded / 1024 / 1024:.2f} MB")

        try:
            with requests.get(
                ZIP_URL,
                headers=headers,
                stream=True,
                timeout=(30, 180)
            ) as response:

                print("Server response:", response.status_code)

                if downloaded > 0:

                    if response.status_code == 206:
                        content_range = response.headers.get(
                            "Content-Range", ""
                        )

                        if not content_range.startswith(
                            f"bytes {downloaded}-"
                        ):
                            print("Invalid resume position. File preserved.")
                            return

                        mode = "ab"

                    elif response.status_code == 200:
                        print(
                            "Server ignored resume request. "
                            "Existing ZIP preserved."
                        )
                        print("No data was overwritten.")
                        return

                    else:
                        response.raise_for_status()
                        return

                else:
                    response.raise_for_status()

                    if response.status_code != 200:
                        print("Unexpected server response.")
                        return

                    mode = "wb"

                with open(zip_path, mode) as file:

                    for chunk in response.iter_content(
                        chunk_size=256 * 1024
                    ):
                        if chunk:
                            file.write(chunk)
                            file.flush()

                            size = zip_path.stat().st_size

                            print(
                                f"\rDownloaded: "
                                f"{size / 1024 / 1024:.2f} MB",
                                end="",
                                flush=True
                            )

            print("\nDownload completed!")
            print("Saved at:", zip_path)
            return

        except requests.RequestException as error:
            print("\nDownload interrupted:", error)

            if attempt < 7:
                print("Retrying in 5 seconds...")
                time.sleep(5)

    print("\nDownload could not be completed.")


if __name__ == "__main__":
    download_dataset()
