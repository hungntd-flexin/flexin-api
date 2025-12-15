#!/usr/bin/env python3

import os
import json
import sys
import subprocess
import requests
from datetime import datetime, timedelta

# === PATHS ===
API_BASE = r"C:\Users\Admin\Desktop\Flexin\flexin-api"

JS_LOGIN = os.path.join(API_BASE, "login", "js_login.py")
CREATE_RESUME = os.path.join(API_BASE, "resume", "create_resume.py")
TOKEN_FILE = os.path.join(API_BASE, "config", "token_job_seeker.json")

POST_ID_FILE = os.path.join(os.path.dirname(__file__), "last_job_seeker_post_id.json")


# === STEP 1: LOGIN ===
def run_login():
    print("\n=== STEP 1: LOGIN JOB SEEKER ===")
    result = subprocess.run(["python", JS_LOGIN], capture_output=True, text=True)
    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        sys.exit("❌ Login failed — cannot continue")


# === STEP 2: LOAD TOKEN + USER ID ===
def load_token_and_user():
    if not os.path.exists(TOKEN_FILE):
        sys.exit("❌ Token file not found after login")

    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data["job_seeker_token"], data["job_seeker_user_id"]


# === STEP 3: CREATE RESUME ===
def run_create_resume():
    print("\n=== STEP 2: CREATE RESUME ===")
    result = subprocess.run(["python", CREATE_RESUME], capture_output=True, text=True)
    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        sys.exit("❌ Create resume failed")

    # Resume script must save resume_id to file
    resume_file = os.path.join(API_BASE, "resume", "last_resume_id.json")
    if not os.path.exists(resume_file):
        sys.exit("❌ Resume ID file not found")

    with open(resume_file, "r", encoding="utf-8") as f:
        return json.load(f)["resume_id"]


# === STEP 4: CREATE JOB SEEKER POST ===
def create_post(job_seeker_token, job_seeker_id, resume_id):
    print("\n=== STEP 3: CREATE JOB SEEKER POST ===")

    url = "https://api.flexin.dev/v1/mobile/job-seeker-posts"

    headers = {
        "Authorization": job_seeker_token,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    # Time dynamic
    start_time = datetime.now()
    end_time = start_time + timedelta(days=40)

    start_time_str = start_time.strftime("%Y-%m-%dT%H:%M:%S.%f")
    end_time_str = end_time.strftime("%Y-%m-%dT%H:%M:%S.%f")

    payload = {
        "jobSeekerId": job_seeker_id,
        "title": "Tin tìm việc Flx v1",
        "industry": "technology_it",
        "resumeId": resume_id,
        "description": "Auto create job seeker post for delete test",
        "jobType": "PART_TIME",
        "contractType": "SHORT_TERM",
        "workType": "ONSITE",
        "location": {
            "id": 0,
            "provinceCode": 1,
            "provinceName": "Thành phố Hà Nội",
            "wardCode": 103,
            "wardName": "Phường Tây Hồ",
            "detailAddress": "01 Tây Hồ",
            "latitude": 0.0,
            "longitude": 0.0
        },
        "salary": {
            "min": 50000,
            "max": 100000,
            "currency": "VND",
            "period": "HOUR"
        },
        "educations": [],
        "detailedSchedule": {},
        "skills": [
            "system_administration",
            "problem_solving",
            "software_development"
        ],
        "languages": ["sw", "it", "de"],
        "startTime": start_time_str,
        "endTime": end_time_str,
        "workingHourPerDay": 4,
        "workingDays": [
            "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"
        ],
        "workingShifts": [
            "EVENING", "AFTERNOON", "MORNING"
        ],
        "featureDuration": 3,
        "isFeatureJob": True,
        "isEnableEmailNotification": True,
        "isEnableInformation": False,
        "isAutoAcceptInterviewInvitation": True,
        "isReady": True,
        "status": "ACTIVE"
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=30)

    print("Status:", resp.status_code)
    try:
        print(json.dumps(resp.json(), ensure_ascii=False, indent=2))
    except:
        print(resp.text)

    if resp.status_code != 200:
        sys.exit("❌ Create job seeker post failed")

    post_id = resp.json()["data"]["id"]

    with open(POST_ID_FILE, "w", encoding="utf-8") as f:
        json.dump({"post_id": post_id}, f, indent=2)

    print(f"✅ Job seeker post created & saved: {post_id}")


# === MAIN FLOW ===
def main():
    run_login()
    job_seeker_token, job_seeker_id = load_token_and_user()
    resume_id = run_create_resume()
    create_post(job_seeker_token, job_seeker_id, resume_id)


if __name__ == "__main__":
    main()
