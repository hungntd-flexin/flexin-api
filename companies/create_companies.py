#!/usr/bin/env python3

import requests
import json
import os
import sys

# ===== PATH =====
BASE_DIR = r"C:\Users\Admin\Desktop\Flexin\flexin-api"
TOKEN_FILE = os.path.join(BASE_DIR, "config", "token_employer.json")
OUTPUT_FILE = os.path.join(BASE_DIR, "companies", "last_company_id.json")

# ===== LOAD TOKEN =====
def load_token():
    if not os.path.exists(TOKEN_FILE):
        sys.exit("❌ Token file not found")

    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    if "employer_token" not in data:
        sys.exit("❌ employer_token missing")

    return data["employer_token"]


# ===== CREATE COMPANY =====
def create_company(token):
    url = "https://api.flexin.dev/v1/mobile/companies"

    headers = {
        "Authorization": token,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    payload = {
        "name": "Company Auto Delete",
        "industryId": 2,
        "description": "Auto create for delete test",
        "address": {
            "provinceCode": 1,
            "wardCode": 25,
            "detailAddress": None,
            "latitude": 0.0,
            "longitude": 0.0
        }
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=30)

    print("Create company status:", resp.status_code)
    try:
        print(json.dumps(resp.json(), indent=2, ensure_ascii=False))
    except:
        print(resp.text)

    if resp.status_code != 200:
        sys.exit("❌ Create company failed")

    return resp.json()["data"]["id"]


# ===== GET COMPANY DETAIL TO EXTRACT BRANCH ID =====
def get_branch_id(token, company_id):
    url = f"https://api.flexin.dev/v1/mobile/companies/{company_id}"

    headers = {
        "Authorization": token,
        "Accept": "application/json"
    }

    resp = requests.get(url, headers=headers, timeout=30)

    print("Fetch company detail status:", resp.status_code)

    data = resp.json()

    try:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    except:
        print(resp.text)

    if resp.status_code != 200:
        sys.exit("❌ Cannot fetch company detail")

    branches = data["data"].get("branches", [])

    if not branches:
        sys.exit("❌ Company has no branches")

    # ✅ Lấy branch đầu tiên (isDefault = true)
    branch_id = branches[0]["id"]

    return branch_id


# ===== MAIN =====
def main():
    token = load_token()

    # 1. Create company
    company_id = create_company(token)

    # 2. Fetch branch id
    branch_id = get_branch_id(token, company_id)

    # 3. Save both to file
    output = {
        "company_id": company_id,
        "branch_id": branch_id
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Saved company_id={company_id}, branch_id={branch_id}")
    print(f"✅ File: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
