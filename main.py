import requests
import ipfshttpclient
import json
import time

# === CONFIGURATION ===
RPC_URL = "https://api.calibration.node.glif.io/rpc/v0"
WALLET_ADDRESS = "t1xyz..."  # Replace with your testnet wallet
MINER_ID = "t01000"          # Replace with a Calibration testnet miner
ENCRYPTED_BLOB_PATH = "blob.enc"
DEAL_DURATION = 518400       # ~180 days
START_EPOCH = 2000000        # Adjust based on current chain height
VERIFIED_DEAL = False
STORAGE_PRICE = "0"          # AttoFIL

# === RPC WRAPPER ===
def lotus_rpc(method, params=None):
    payload = {
        "jsonrpc": "2.0",
        "method": method,
        "params": params or [],
        "id": 1
    }
    response = requests.post(RPC_URL, json=payload)
    response.raise_for_status()
    return response.json()["result"]

# === STEP 1: Upload Blob to IPFS ===
def upload_to_ipfs(path):
    client = ipfshttpclient.connect("/ip4/127.0.0.1/tcp/5001")
    res = client.add(path)
    return res["Hash"]

# === STEP 2: Build Deal Proposal ===
def build_deal(cid):
    return {
        "Data": {
            "TransferType": "graphsync",
            "Root": {"/": cid},
            "PieceCid": None,
            "PieceSize": 1048576  # 1 MiB
        },
        "Wallet": WALLET_ADDRESS,
        "Miner": MINER_ID,
        "EpochPrice": STORAGE_PRICE,
        "MinBlocksDuration": DEAL_DURATION,
        "ProviderCollateral": "0",
        "ClientCollateral": "0",
        "DealStartEpoch": START_EPOCH,
        "FastRetrieval": True,
        "VerifiedDeal": VERIFIED_DEAL
    }

# === STEP 3: Submit Deal ===
def submit_deal(deal):
    return lotus_rpc("Filecoin.ClientStartDeal", [deal])

# === STEP 4: Monitor Deal ===
def get_deal_info(deal_cid):
    return lotus_rpc("Filecoin.ClientGetDealInfo", [{"/": deal_cid}])

# === MAIN FLOW ===
def main():
    print("🔐 Uploading encrypted blob to IPFS...")
    cid = upload_to_ipfs(ENCRYPTED_BLOB_PATH)
    print(f"✅ IPFS CID: {cid}")

    print("📝 Building deal proposal...")
    deal = build_deal(cid)

    print("🚀 Submitting deal to Glif RPC...")
    deal_cid = submit_deal(deal)
    print(f"📡 Deal submitted. CID: {deal_cid['/']}")

    print("⏳ Waiting for deal confirmation...")
    time.sleep(10)
    info = get_deal_info(deal_cid["/"])
    print("📊 Deal Info:", json.dumps(info, indent=2))

if __name__ == "__main__":
    main()