import requests
import os
from urllib.parse import urlparse
import hashlib
import uuid

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    # Get multiple URLs from user
    urls = input("Please enter one or more image URLs (separated by spaces): ").split()

    # Create directory if it doesn't exist
    os.makedirs("Fetched_Images", exist_ok=True)

    # Keep track of already downloaded images using hashes
    downloaded_hashes = set()

    for url in urls:
        try:
            # Fetch the image with timeout
            response = requests.get(url, timeout=10, stream=True)
            response.raise_for_status()

            # ✅ Precaution: Verify it's actually an image before saving
            content_type = response.headers.get("Content-Type", "")
            if not content_type.startswith("image/"):
                print(f"⚠️ Skipped {url} (Not an image, got {content_type})")
                continue

            # Extract filename from URL or generate one
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            if not filename:
                ext = content_type.split("/")[-1] if "/" in content_type else "jpg"
                filename = f"image_{uuid.uuid4().hex}.{ext}"

            filepath = os.path.join("Fetched_Images", filename)

            # Read image content
            file_bytes = response.content

            # ✅ Prevent duplicates: Compare hashes of file content
            file_hash = hashlib.md5(file_bytes).hexdigest()
            if file_hash in downloaded_hashes:
                print(f"⚠️ Duplicate detected. Skipping {filename}")
                continue
            downloaded_hashes.add(file_hash)

            # ✅ Save image in binary mode
            with open(filepath, "wb") as f:
                f.write(file_bytes)

            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")

        except requests.exceptions.HTTPError as e:
            print(f"✗ HTTP error for {url}: {e}")
        except requests.exceptions.ConnectionError:
            print(f"✗ Connection error for {url}")
        except requests.exceptions.Timeout:
            print(f"✗ Timeout while fetching {url}")
        except Exception as e:
            print(f"✗ Unexpected error for {url}: {e}")

    print("\n🌍 Connection strengthened. Community enriched. Images shared responsibly.")

if __name__ == "__main__":
    main()
