#!/usr/bin/env python3
import subprocess
import json
import sys
import os
import requests
from datetime import datetime

# ===== BASE DIR =====
BASE_DIR = r"C:\Users\Admin\Desktop\Flexin\flexin-api"

# ===== PATHS =====
CREATE_INTERVIEW_SCRIPT = os.path.join(BASE_DIR, "interview", "create_interview.py")
INTERVIEW_ID_FILE = os.path.join(BASE_DIR, "interview", "last_interview_id.json")

TOKEN_EMP_FILE = os.path.join(BASE_DIR, "config", "token_employer.json")
TOKEN_JS_FILE = os.path.join(BASE_DIR, "config", "token_job_seeker.json")

# ===== API CONFIG =====
BASE_URL = "https://api.flexin.dev/v1/mobile/interviews/{id}/video-call"

# ===== DEVICE INFO =====
DEVICE_ID = "8b0e79f7-d77f-4b39-a053-e97f1f14e74b"
IP_ADDRESS = "10.0.2.15"


# ===== UTIL =====
def load_token(path, key):
    if not os.path.exists(path):
        sys.exit(f"Token file not found: {path}")

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if key not in data:
        sys.exit(f"Token key '{key}' missing in {path}")

    return data[key]


def send_put(url, token, payload):
    headers = {
        "Authorization": token,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    resp = requests.put(url, headers=headers, json=payload, timeout=30)
    print("Status:", resp.status_code)

    try:
        print(json.dumps(resp.json(), indent=2, ensure_ascii=False))
    except:
        print(resp.text)

    return resp.status_code == 200


# ===== STEP 1: RUN CREATE INTERVIEW SCRIPT =====
def run_create_interview():
    print("\n=== RUN: CREATE INTERVIEW ===")

    result = subprocess.run(
        ["python", CREATE_INTERVIEW_SCRIPT],
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        sys.exit("Create interview script failed")


# ===== STEP 2: LOAD INTERVIEW ID =====
def load_interview_id():
    if not os.path.exists(INTERVIEW_ID_FILE):
        sys.exit("Interview ID file not found")

    with open(INTERVIEW_ID_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    if "interview_id" not in data:
        sys.exit("interview_id missing in JSON file")

    return data["interview_id"]


# ===== STEP 3: EMPLOYER START CALL =====
def employer_start_call(interview_id, emp_token):
    print("\n=== EMPLOYER START VIDEO CALL ===")

    url = BASE_URL.format(id=interview_id) + "/start"

    # MUST BE LocalDateTime WITHOUT timezone
    time_value = datetime.now().strftime("%Y-%m-%dT%H:%M:%S.%f")

    payload = {
        "id": interview_id,
        "time": time_value,  # MUST NOT BE NULL
        "type": "START",
        "deviceId": DEVICE_ID,
        "ipAddress": IP_ADDRESS
    }

    return send_put(url, emp_token, payload)


# ===== STEP 4: JOB SEEKER JOIN CALL =====
def job_seeker_join_call(interview_id, js_token):
    print("\n=== JOB SEEKER JOIN VIDEO CALL ===")

    url = BASE_URL.format(id=interview_id) + "/join"

    payload = {
        "interviewId": interview_id,           # ✅ đúng key
        "actionType": "JOIN",                  # ✅ đúng key
        "deviceId": DEVICE_ID,
        "ipAddress": IP_ADDRESS
    }

    headers = {
        "Authorization": js_token,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=30)

    print("Status:", resp.status_code)
    try:
        print(json.dumps(resp.json(), indent=2, ensure_ascii=False))
    except:
        print(resp.text)

    return resp.status_code == 200


# ===== STEP 5: EMPLOYER END CALL =====
def employer_end_call(interview_id, emp_token, minutes=1):
    print("\n=== EMPLOYER END VIDEO CALL ===")

    url = BASE_URL.format(id=interview_id) + "/end"

    time_value = datetime.now().strftime("%Y-%m-%dT%H:%M:%S.%f")  # ✅ FIXED

    payload = {
        "id": interview_id,
        "time": time_value,
        "minutes": minutes,
        "type": "END",
        "deviceId": DEVICE_ID,
        "ipAddress": IP_ADDRESS
    }

    headers = {
        "Authorization": emp_token,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    resp = requests.put(url, headers=headers, json=payload, timeout=30)

    print("Status:", resp.status_code)
    try:
        print(json.dumps(resp.json(), indent=2, ensure_ascii=False))
    except:
        print(resp.text)

    return resp.status_code == 200


# ===== MAIN FLOW =====
def main():
    # Load tokens from file
    emp_token = load_token(TOKEN_EMP_FILE, "employer_token")
    js_token = load_token(TOKEN_JS_FILE, "job_seeker_token")

    print("Loaded Employer Token")
    print("Loaded Job Seeker Token")

    # 1. Tạo interview
    run_create_interview()

    # 2. Lấy interview_id
    interview_id = load_interview_id()
    print(f"INTERVIEW ID = {interview_id}")

    # 3. Employer start
    if not employer_start_call(interview_id, emp_token):
        sys.exit("Employer start call failed")

    # 4. Job seeker join
    if not job_seeker_join_call(interview_id, js_token):
        sys.exit("Job seeker join call failed")

    # 5. Employer end
    if not employer_end_call(interview_id, emp_token, minutes=1):
        sys.exit("Employer end call failed")

    print("\n=== VIDEO CALL FLOW COMPLETED ===")


if __name__ == "__main__":
    main()
