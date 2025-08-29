import requests
import base64
import time

# === CONFIGURATION ===
API_KEY = "db52a5d6-05f8-40c0-940a-5626fe4ac698"
API_SECRET = "nwwSWi2$t5jQ"
BUCKET_UUID = "739d62d5-e3a9-4ef8-add2-49c46caab76e"
FILE_PATH = "blob.enc"
FILE_NAME = "blob.enc"
CONTENT_TYPE = "application/octet-stream"

# === AUTH HEADER ===
def get_auth_header():
    credentials = f"{API_KEY}:{API_SECRET}"
    encoded = base64.b64encode(credentials.encode()).decode()
    return {
        "Authorization": f"Basic {encoded}",
        "Content-Type": "application/json"
    }

# === STEP 1: Request Upload URL ===
def request_upload_url():
    url = f"https://api.apillon.io/storage/buckets/{BUCKET_UUID}/upload"
    headers = get_auth_header()
    payload = {
        "files": [
            {
                "fileName": FILE_NAME,
                "contentType": CONTENT_TYPE
            }
        ]
    }
    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    data = response.json()["data"]
    file_data = data["files"][0]
    return file_data["url"], data["sessionUuid"], file_data["fileUuid"]

# === STEP 2: Upload File ===
def upload_file(upload_url):
    with open(FILE_PATH, "rb") as f:
        file_data = f.read()
    headers = {
        "Content-Type": CONTENT_TYPE
    }
    response = requests.put(upload_url, headers=headers, data=file_data)
    response.raise_for_status()

# === STEP 3: End Upload Session ===
def end_upload_session(bucket_uuid, session_uuid):
    url = f"https://api.apillon.io/storage/buckets/{bucket_uuid}/upload/{session_uuid}/end"
    headers = get_auth_header()
    response = requests.post(url, headers=headers)
    response.raise_for_status()
    print("✅ Upload session ended. File is syncing to IPFS...")

# === STEP 4: Retrieve CID ===
def get_ipfs_cid(bucket_uuid, file_uuid, retries=10, delay=5):
    url = f"https://api.apillon.io/storage/buckets/{bucket_uuid}/files?page=1&size=1000"
    headers = get_auth_header()
    for attempt in range(retries):
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        files = response.json()["data"]["items"]
        for file in files:
            if file.get("fileUuid") == file_uuid:
                cid = file.get("CID")
                if cid:
                    print(f"📦 IPFS CID: {cid}")
                    return cid
                else:
                    print(f"⏳ CID not yet available. Retrying in {delay}s... ({attempt+1}/{retries})")
                    time.sleep(delay)
                    break
        else:
            print(f"⏳ File UUID not found. Retrying in {delay}s... ({attempt+1}/{retries})")
            time.sleep(delay)
    print("⚠️ CID still unavailable after retries.")
    return None

# === MAIN FLOW ===
def main():
    upload_url, session_uuid, file_uuid = request_upload_url()
    upload_file(upload_url)
    end_upload_session(BUCKET_UUID, session_uuid)
    get_ipfs_cid(BUCKET_UUID, file_uuid)

if __name__ == "__main__":
    main()
