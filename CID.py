import requests
import base64
import time

# === CONFIGURATION ===
API_KEY = "db52a5d6-05f8-40c0-940a-5626fe4ac698"
API_SECRET = "nwwSWi2$t5jQ"

# === AUTH HEADER ===
def get_auth_header():
    credentials = f"{API_KEY}:{API_SECRET}"
    encoded = base64.b64encode(credentials.encode()).decode()
    return {
        "Authorization": f"Basic {encoded}",
        "Content-Type": "application/json"
    }

# === CID RETRIEVAL FUNCTION ===
def get_ipfs_cid(bucket_uuid, file_uuid):
    url = f"https://api.apillon.io/storage/buckets/{bucket_uuid}/files"
    headers = get_auth_header()
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print("❌ Bucket file listing failed.")
        print("Status:", response.status_code)
        print("Response:", response.text)
        response.raise_for_status()
    files = response.json()["data"]["items"]
    for file in files:
        if file.get("fileUuid") == file_uuid:
            cid = file.get("ipfs", {}).get("cid")
            if cid:
                print(f"📦 IPFS CID: {cid}")
                return cid
            else:
                print("⏳ CID not yet available. Try again later.")
                return None
    print("⚠️ File UUID not found in bucket.")
    return None

# === USAGE ===
if __name__ == "__main__":
    # Insert your file UUID here
    file_uuid = "c4c996e7-044b-43a1-ad1d-0a9612ea7dcb"  # Replace with your actual UUID
    get_ipfs_cid("739d62d5-e3a9-4ef8-add2-49c46caab76e", file_uuid)