# ============================================
# FLOW HOÀN TẤT
# - Tạo công ty
# - Tạo bài đăng
# - Tạo CV
# - Apply job
# - Tìm application
# - Tạo interview
# - Job seeker accept interview
# ============================================

#!/usr/bin/env python3
import subprocess
import json
import sys
import os
import requests
from datetime import datetime, timedelta, timezone
import time

BASE_DIR = r"C:\Users\Admin\Desktop\Flexin\flexin-api"

# ========= SCRIPT PATHS =========
JS_LOGIN_SCRIPT = os.path.join(BASE_DIR, "login", "js_login.py")
EMP_LOGIN_SCRIPT = os.path.join(BASE_DIR, "login", "emp_login.py")
CREATE_COMPANY_SCRIPT = os.path.join(BASE_DIR, "companies", "create_companies.py")
CREATE_RESUME_SCRIPT = os.path.join(BASE_DIR, "resume", "create_resume.py")
CREATE_EMP_POST_SCRIPT = os.path.join(BASE_DIR, "post", "create_emp_post.py")

# ========= DATA FILES =========
JS_TOKEN_FILE = os.path.join(BASE_DIR, "config", "token_job_seeker.json")
EMP_TOKEN_FILE = os.path.join(BASE_DIR, "config", "token_employer.json")

COMPANY_ID_FILE = os.path.join(BASE_DIR, "companies", "last_company_id.json")
RESUME_ID_FILE = os.path.join(BASE_DIR, "resume", "last_resume_id.json")
EMP_POST_ID_FILE = os.path.join(BASE_DIR, "post", "last_employer_post_id.json")

# ========= API =========
APPLY_JOB_URL = "https://api.flexin.dev/v1/mobile/employer-posts/{post_id}/application"
SEARCH_APPLICATION_URL = "https://api.flexin.dev/v1/mobile/employer-posts/application/search"
CREATE_INTERVIEW_URL = "https://api.flexin.dev/v1/mobile/interviews/employer/create"
ACCEPT_INTERVIEW_URL = "https://api.flexin.dev/v1/mobile/interviews/{interview_id}/accept"


# ========= UTILS =========
def safe_print(msg):
    """Print không Unicode để tránh lỗi cp1252."""
    try:
        print(msg)
    except:
        print(msg.encode("ascii", "ignore").decode())


def run_script(script_path, step_name):
    safe_print(f"\n=== {step_name} ===")
    result = subprocess.run(["python", script_path], capture_output=True, text=True)

    # stdout có thể chứa tiếng Việt → in an toàn
    safe_print(result.stdout)

    if result.returncode != 0:
        safe_print(result.stderr)
        sys.exit(1)


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ============================================
# STEP 3: JOB SEEKER APPLY JOB
# ============================================
def apply_job(post_id, resume_id, js_token):
    safe_print("\n=== STEP 3: APPLY JOB ===")

    headers = {
        "Authorization": js_token,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    payload = {"resumeId": resume_id}

    resp = requests.post(
        APPLY_JOB_URL.format(post_id=post_id),
        headers=headers,
        json=payload,
        timeout=30
    )

    safe_print(f"Status: {resp.status_code}")

    # Không print JSON → ghi file
    with open("apply_job_response.json", "w", encoding="utf-8") as f:
        json.dump(resp.json(), f, indent=2, ensure_ascii=False)

    if resp.status_code != 200:
        sys.exit("Apply job failed")

    time.sleep(2)


# ============================================
# STEP 4: EMPLOYER SEARCH APPLICATION
# ============================================
def search_post_application(emp_token, post_id, employer_id):
    safe_print("\n=== STEP 4: SEARCH POST APPLICATION ===")

    headers = {
        "Authorization": emp_token,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    payload = {
        "page": 0,
        "limit": 20,
        "postIds": [post_id],
        "sortBy": "createdAt",
        "sortOrder": "desc",
        "statuses": [],
        "employerIds": []
    }

    resp = requests.post(
        SEARCH_APPLICATION_URL,
        headers=headers,
        json=payload,
        timeout=30
    )

    safe_print(f"Status: {resp.status_code}")

    data = resp.json()

    # Ghi JSON ra file thay vì print
    with open("search_application_response.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    if resp.status_code != 200 or not data.get("data"):
        sys.exit("No post application found")

    return data["data"][0]["id"]


# ============================================
# ============================================
# STEP 5: EMPLOYER CREATE INTERVIEW
# ============================================
def create_interview(emp_token, js_user_id, company_id, post_id, post_application_id):
    safe_print("\n=== STEP 5: EMP SETUP INTERVIEW ===")

    VN_TZ = timezone(timedelta(hours=7))
    scheduled_time = (
        datetime.now(VN_TZ) + timedelta(minutes=5)
    ).strftime("%Y-%m-%dT%H:%M:%S.000")

    headers = {
        "Authorization": emp_token,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    payload = {
        "jobSeekerId": js_user_id,
        "companyId": company_id,
        "postId": post_id,
        "postApplicationId": post_application_id,
        "scheduledTime": scheduled_time,
        "durationMinutes": 15,
        "interviewCategory": "EMPLOYER_INTERVIEW",
        "joinMeetingUserIds": []
    }

    resp = requests.post(
        CREATE_INTERVIEW_URL,
        headers=headers,
        json=payload,
        timeout=30
    )

    safe_print(f"Status: {resp.status_code}")

    data = resp.json()

    # Ghi JSON response ra file (debug)
    with open("create_interview_response.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    if resp.status_code != 200:
        sys.exit("Create interview failed")

    # Lấy interview_id
    interview_id = data["data"]["id"]

    # ===== SAVE INTERVIEW ID TO FILE =====
    output_path = os.path.join(BASE_DIR, "interview", "last_interview_id.json")
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump({"interview_id": interview_id}, f, indent=2, ensure_ascii=False)
        safe_print("Interview ID saved to last_interview_id.json")
    except Exception as e:
        safe_print(f"Failed to save interview ID file: {e}")
        sys.exit(1)

    return interview_id


# ============================================
# STEP 6: JOB SEEKER ACCEPT INTERVIEW
# ============================================
def accept_interview(interview_id, js_token):
    safe_print("\n=== STEP 6: JS ACCEPT INTERVIEW ===")

    headers = {
        "Authorization": js_token,
        "Accept": "application/json"
    }

    resp = requests.put(
        ACCEPT_INTERVIEW_URL.format(interview_id=interview_id),
        headers=headers,
        timeout=30
    )

    safe_print(f"Status: {resp.status_code}")

    # Ghi JSON ra file
    with open("accept_interview_response.json", "w", encoding="utf-8") as f:
        json.dump(resp.json(), f, indent=2, ensure_ascii=False)

    if resp.status_code != 200:
        sys.exit("Accept interview failed")


# ============================================
# MAIN FLOW
# ============================================
def main():
    run_script(EMP_LOGIN_SCRIPT, "STEP 1.1: LOGIN EMPLOYER")
    run_script(JS_LOGIN_SCRIPT, "STEP 1.2: LOGIN JOB SEEKER")

    emp_data = load_json(EMP_TOKEN_FILE)
    js_data = load_json(JS_TOKEN_FILE)

    emp_token = emp_data["employer_token"]
    employer_id = emp_data["employer_user_id"]

    js_token = js_data["job_seeker_token"]
    js_user_id = js_data["job_seeker_user_id"]

    run_script(CREATE_COMPANY_SCRIPT, "STEP 2.1: CREATE COMPANY")
    company_id = load_json(COMPANY_ID_FILE)["company_id"]

    run_script(CREATE_EMP_POST_SCRIPT, "STEP 2.2: CREATE EMP POST")
    post_id = load_json(EMP_POST_ID_FILE)["post_id"]

    run_script(CREATE_RESUME_SCRIPT, "STEP 2.3: CREATE RESUME")
    resume_id = load_json(RESUME_ID_FILE)["resume_id"]

    apply_job(post_id, resume_id, js_token)

    post_application_id = search_post_application(emp_token, post_id, employer_id)

    interview_id = create_interview(
        emp_token, js_user_id, company_id, post_id, post_application_id
    )

    accept_interview(interview_id, js_token)

    safe_print("\n=== FULL INTERVIEW FLOW COMPLETED SUCCESSFULLY ===")


if __name__ == "__main__":
    main()
