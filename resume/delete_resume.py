#!/usr/bin/env python3

import os
import json
import sys
import requests

# === Token path ===
TOKEN_FILE = r"C:\Users\Admin\Desktop\Flexin\flexin-admin-automation\config\token.json"

# === Resume id file ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ID_FILE = os.path.join(BASE_DIR, "resume", "last_resume_id.json")

def load_tokens():
    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def load_resume_id():
    if not os.path.exists(ID_FILE):
        print("❌ Không tìm thấy file last_resume_id.json")
        sys.exit(1)

    with open(ID_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    resume_id = data.get("resume_id")
    if not resume_id:
        print("❌ File không có resume_id")
        sys.exit(1)

    return resume_id

def main():
    tokens = load_tokens()
    job_seeker_token = tokens["job_seeker_token"]

    resume_id = load_resume_id()
    url = f"https://api.flexin.dev/v1/mobile/resumes/{resume_id}"

    headers = {
        "Authorization": job_seeker_token,  # KHÔNG thêm Bearer
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    try:
        resp = requests.delete(url, headers=headers, timeout=30)
    except requests.exceptions.RequestException as e:
        print("❌ Request failed:", e)
        sys.exit(2)

    print("Delete resume status:", resp.status_code)

    try:
        data = resp.json()
        print(json.dumps(data, ensure_ascii=False, indent=2))
    except:
        print(resp.text)

    if not (200 <= resp.status_code < 300):
        print("❌ Delete resume failed")
        sys.exit(1)

    # === Xóa file id sau khi delete thành công ===
    try:
        os.remove(ID_FILE)
        print(f"✅ Resume {resume_id} deleted & id file removed")
    except Exception as e:
        print("⚠️ Delete ok nhưng không xóa được file id:", e)

if __name__ == "__main__":
    main()
