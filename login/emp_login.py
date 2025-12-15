#!/usr/bin/env python3
import json
import sys
import os
import requests

LOGIN_URL = "https://api.flexin.dev/v1/mobile/auth/login"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN_FILE = os.path.join(BASE_DIR, "config", "token_employer.json")

HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json"
}

PAYLOAD = {
    "phone": "0343616418",           # 🔁 account employer
    "password": "Flexin123@",
    "deviceId": "8b0e79f7-d77f-4b39-a053-e97f1f14e74b",
    "deviceName": "samsung SM-S908E"
}

def main():
    resp = requests.post(LOGIN_URL, headers=HEADERS, json=PAYLOAD, timeout=30)
    print("Login EMP status:", resp.status_code)

    body = resp.json()
    print(json.dumps(body, ensure_ascii=False, indent=2))

    if resp.status_code != 200 or not body.get("success"):
        print("Employer login failed")
        sys.exit(1)

    try:
        token = body["data"]["token"]
        user_id = body["data"]["user"]["userId"]
    except KeyError as e:
        print("Missing field:", e)
        sys.exit(1)

    os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)

    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        json.dump({
            "employer_token": f"Bearer {token}",
            "employer_user_id": user_id
        }, f, indent=2)

    print(f"Employer login OK | user_id={user_id}")

if __name__ == "__main__":
    main()
