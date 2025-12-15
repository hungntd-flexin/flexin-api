#!/usr/bin/env python3

import os
import json
import sys
import requests

# === Token path ===
TOKEN_FILE = r"C:\Users\Admin\Desktop\Flexin\flexin-admin-automation\config\token.json"

# === File lưu post id ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ID_FILE = os.path.join(BASE_DIR, "post", "last_employer_post_id.json")

def load_tokens():
    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def load_post_id():
    if not os.path.exists(ID_FILE):
        print("❌ Không tìm thấy file post id")
        sys.exit(1)
    with open(ID_FILE, "r", encoding="utf-8") as f:
        return json.load(f)["post_id"]

def main():
    tokens = load_tokens()
    employer_token = tokens["employer_token"]

    post_id = load_post_id()
    url = f"https://api.flexin.dev/v1/mobile/employer-posts/{post_id}"

    headers = {
        "Authorization": employer_token,   # token đã có Bearer
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    try:
        resp = requests.delete(url, headers=headers, timeout=30)
    except requests.exceptions.RequestException as e:
        print("❌ Request failed:", e)
        sys.exit(2)

    print("Delete status:", resp.status_code)

    try:
        print(json.dumps(resp.json(), ensure_ascii=False, indent=2))
    except:
        print(resp.text)

    if not (200 <= resp.status_code < 300):
        print("❌ Delete employer post failed")
        sys.exit(1)

    # === XÓA FILE ID SAU KHI DELETE OK ===
    try:
        os.remove(ID_FILE)
        print(f"Employer post {post_id} deleted & id file removed")
    except Exception as e:
        print("Xóa post thành công nhưng không xóa được file id:", e)

if __name__ == "__main__":
    main()
