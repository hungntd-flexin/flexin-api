#!/usr/bin/env python3

import os
import json
import sys
import requests
from datetime import datetime, timedelta

BASE_DIR = r"C:\Users\Admin\Desktop\Flexin\flexin-api"

# ===== PATHS =====
EMP_LOGIN = os.path.join(BASE_DIR, "login", "emp_login.py")
TOKEN_FILE = os.path.join(BASE_DIR, "config", "token_employer.json")
COMPANY_OUTPUT = os.path.join(BASE_DIR, "companies", "last_company_id.json")
POST_OUTPUT = os.path.join(BASE_DIR, "post", "last_employer_post_id.json")


# ============================================
# STEP 1 — LOGIN EMPLOYER
# ============================================
def run_login():
    print("\n=== STEP 1: LOGIN EMPLOYER ===")
    result = os.system(f"python {EMP_LOGIN}")
    if result != 0:
        sys.exit("❌ Employer login failed")


def load_token_and_user():
    if not os.path.exists(TOKEN_FILE):
        sys.exit("❌ Token file not found")

    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data["employer_token"], data["employer_user_id"]


# ============================================
# STEP 2 — CREATE COMPANY + GET BRANCH ID
# ============================================
def create_company(token):
    print("\n=== STEP 2: CREATE COMPANY ===")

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

    data = resp.json()
    print(json.dumps(data, indent=2, ensure_ascii=False))

    if resp.status_code != 200:
        sys.exit("❌ Create company failed")

    return data["data"]["id"]


def get_branch_id(token, company_id):
    print("\n=== FETCH COMPANY DETAIL ===")

    url = f"https://api.flexin.dev/v1/mobile/companies/{company_id}"

    headers = {
        "Authorization": token,
        "Accept": "application/json"
    }

    resp = requests.get(url, headers=headers, timeout=30)
    print("Fetch status:", resp.status_code)

    data = resp.json()
    print(json.dumps(data, indent=2, ensure_ascii=False))

    if resp.status_code != 200:
        sys.exit("❌ Cannot fetch company detail")

    branches = data["data"]["branches"]
    if not branches:
        sys.exit("❌ No branches found")

    return branches[0]["id"]


# ============================================
# STEP 3 — CREATE EMPLOYER POST
# ============================================
def create_post(token, employer_user_id, branch_id):
    print("\n=== STEP 3: CREATE EMPLOYER POST ===")

    url = "https://api.flexin.dev/v1/mobile/employer-posts"

    headers = {
        "Authorization": token,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    # Time dynamic
    start_time = datetime.now()
    end_time = start_time + timedelta(days=40)

    start_time_str = start_time.strftime("%Y-%m-%dT%H:%M:%S.%f")
    end_time_str = end_time.strftime("%Y-%m-%dT%H:%M:%S.%f")

    payload = {
        "employerId": employer_user_id,
        "branchIds": [branch_id],
        "workType": "ONSITE",
        "title": "Tuyển dụng flx v1",
        "description": "Mô tả công việc",
        "minExperience": 0,
        "maxExperience": 0,
        "jobType": "PART_TIME",
        "companyName": "Công ty FLX Demo v3",
        "detailedSchedule": {},
        "salary": {
            "min": 100000,
            "max": 200000,
            "currency": "VND",
            "period": "HOUR",
            "type": "HOUR"
        },
        "positions": 1,
        "startTime": start_time_str,
        "endTime": end_time_str,
        "workingDays": ["MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY"],
        "workingShifts": ["MORNING","AFTERNOON"],
        "workingHourPerDay": 8,
        "skills": ["pos_operation","ordering_planning"],
        "benefits": ["attractive_bonus","family_benefits"],
        "requirements": "",
        "benefitsText": "Chương trình thưởng hấp dẫn, Phúc lợi gia đình",
        "isFeatureJob": True,
        "featureDuration": 3,
        "status": "ACTIVE",
        "requiredDocuments": [],
        "receiveNotifyNewApplication": True,
        "autoApproveApplication": False,
        "showContactInformation": False,
        "activeDate": start_time_str,
        "urgentHiring": False
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    print("Create post status:", resp.status_code)

    data = resp.json()
    print(json.dumps(data, indent=2, ensure_ascii=False))

    if resp.status_code != 200:
        sys.exit("❌ Create employer post failed")

    post_id = data["data"]["id"]

    with open(POST_OUTPUT, "w", encoding="utf-8") as f:
        json.dump({"post_id": post_id}, f, indent=2)

    print(f"✅ Employer post created & saved: {post_id}")


# ============================================
# MAIN FLOW
# ============================================
def main():
    run_login()

    employer_token, employer_user_id = load_token_and_user()

    company_id = create_company(employer_token)
    branch_id = get_branch_id(employer_token, company_id)

    create_post(employer_token, employer_user_id, branch_id)

    print("\n✅ FLOW COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
