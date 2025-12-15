#!/usr/bin/env python3
import subprocess
import json
import sys
import os
import requests

BASE_DIR = r"C:\Users\Admin\Desktop\Flexin\flexin-api"

# ===== SCRIPT PATHS =====
JS_LOGIN_SCRIPT = os.path.join(BASE_DIR, "login", "js_login.py")
CREATE_RESUME_SCRIPT = os.path.join(BASE_DIR, "resume", "create_resume.py")
CREATE_EMP_POST_SCRIPT = os.path.join(BASE_DIR, "post", "create_emp_post.py")

# ===== DATA FILES =====
JS_TOKEN_FILE = os.path.join(BASE_DIR, "config", "token_job_seeker.json")
RESUME_ID_FILE = os.path.join(BASE_DIR, "resume", "last_resume_id.json")
EMP_POST_ID_FILE = os.path.join(BASE_DIR, "post", "last_employer_post_id.json")

# ===== API =====
APPLY_URL_TEMPLATE = "https://api.flexin.dev/v1/mobile/employer-posts/{post_id}/application"


def run_script(script_path, step_name):
    print(f"\n{step_name}")
    result = subprocess.run(
        ["python", script_path],
        capture_output=True,
        text=True
    )
    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        sys.exit(1)


def load_json_value(path, key):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data[key]
    except Exception as e:
        print(f"Cannot read '{key}' from {path}")
        print("Error:", e)
        sys.exit(1)


def apply_job(post_id, resume_id, token):
    url = APPLY_URL_TEMPLATE.format(post_id=post_id)

    headers = {
        "Authorization": token,   # token đã có Bearer
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    payload = {
        "resumeId": resume_id
    }

    print(f"\nApplying resume {resume_id} to post {post_id}")
    resp = requests.post(url, headers=headers, json=payload, timeout=30)

    print("Status:", resp.status_code)
    try:
        print(json.dumps(resp.json(), ensure_ascii=False, indent=2))
    except Exception:
        print(resp.text)

    if resp.status_code != 200:
        print("Apply job FAILED")
        sys.exit(1)

    print("Apply job SUCCESS")


def main():
    # STEP 1: Login Job Seeker
    run_script(JS_LOGIN_SCRIPT, "STEP 1: LOGIN JOB SEEKER")

    # STEP 2: Create Resume
    run_script(CREATE_RESUME_SCRIPT, "STEP 2: CREATE RESUME")
    resume_id = load_json_value(RESUME_ID_FILE, "resume_id")
    print("Resume ID =", resume_id)

    # STEP 3: Create Employer Post
    run_script(CREATE_EMP_POST_SCRIPT, "STEP 3: CREATE EMPLOYER POST")
    post_id = load_json_value(EMP_POST_ID_FILE, "post_id")
    print("Employer Post ID =", post_id)

    # STEP 4: Apply Job
    token = load_json_value(JS_TOKEN_FILE, "job_seeker_token")
    apply_job(post_id, resume_id, token)

    print("\nAPPLY JOB FLOW COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
