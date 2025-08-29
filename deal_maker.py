import requests
import json

# === CONFIGURATION ===
RPC_URL = "https://api.calibration.node.glif.io/rpc/v1" # Glif Calibration RPC
WALLET_ADDRESS = "f3wnpnggdocyapvt6vkqqrdtdhljyqu3imjpi5cc4yhvz2magawvu3kf6b5yrhwyp5tpri2kj35hwhx3neibha" # Replace with your testnet wallet address
CID = "bafybeiaq7wvbyy3gvxv3x6ereivml4sw2fhdaycct2mdmhitzzcanlxlde" # Replace with CID from IPFS.py
MINER_ID = "t01000" # Replace with target miner ID or use market logic
PRICE_PER_EPOCH = "500000000"  # In attoFIL
DURATION = 2880  # 1 Day in epochs
PIECE_SIZE = 65536  # 4 KiB (adjust to match actual file size)

# === STEP 1: Construct Deal Proposal ===
def make_deal_proposal():
    payload = {
        "jsonrpc": "2.0",
        "method": "Filecoin.ClientStartDeal",
        "params": [{
            "Data": {
                "TransferType": "graphsync",
                "Root": {"/": CID},
                "PieceCid": None,
                "PieceSize": PIECE_SIZE
            },
            "Wallet": WALLET_ADDRESS,
            "Miner": MINER_ID,
            "EpochPrice": PRICE_PER_EPOCH,
            "MinBlocksDuration": DURATION
        }],
        "id": 1
    }
    headers = {"Content-Type": "application/json"}
    response = requests.post(RPC_URL, headers=headers, data=json.dumps(payload))
    if response.status_code != 200:
        print("❌ Deal submission failed.")
        print("Status:", response.status_code)
        print("Response:", response.text)
        response.raise_for_status()
    result = response.json()
    return result.get("result")

# === MAIN FLOW ===
def main():
    print("📦 Submitting Filecoin deal proposal...")
    deal_id = make_deal_proposal()
    print(f"🎉 Deal submitted. Deal ID: {deal_id}")

if __name__ == "__main__":
    main()