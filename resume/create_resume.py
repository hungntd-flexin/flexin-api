#!/usr/bin/env python3

import os
import json
import sys
import requests
from datetime import datetime, timedelta

# === PATHS ===
API_BASE = r"C:\Users\Admin\Desktop\Flexin\flexin-api"
TOKEN_FILE = os.path.join(API_BASE, "config", "token_job_seeker.json")

# === OUTPUT FILE ===
OUTPUT_FILE = os.path.join(API_BASE, "resume", "last_resume_id.json")
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)


# === LOAD TOKEN ===
def load_token():
    if not os.path.exists(TOKEN_FILE):
        sys.exit("❌ Token file not found")

    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    if "job_seeker_token" not in data:
        sys.exit("❌ job_seeker_token missing")

    return data["job_seeker_token"]


# === MAIN ===
def main():
    job_seeker_token = load_token()

    url = "https://api.flexin.dev/v1/mobile/resumes"

    headers = {
        "Authorization": job_seeker_token,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    # === TIME DYNAMIC ===
    now = datetime.now()
    end_40 = now + timedelta(days=40)

    now_str = now.strftime("%Y-%m-%dT%H:%M:%S.000")
    end_40_str = end_40.strftime("%Y-%m-%dT%H:%M:%S.000")

    # === PAYLOAD ===
    payload = {
        "id": 0,
        "name": "CV Auto Tester",
        "description": "CV auto generated for testing",
        "industry": "technology_it",

        "skills": [
            "problem_solving",
            "software_development",
            "system_administration",
            "programming",
            "network_security",
            "data_analysis"
        ],

        # ✅ WORK EXPERIENCE — dynamic time
        "workExperiences": [
            {
                "id": 0,
                "company": "Auto Company",
                "position": "Automation Tester",
                "description": "Auto generated work experience",
                "startDate": now_str,
                "endDate": end_40_str,
                "resumeId": 0
            }
        ],

        # ✅ EDUCATION — dynamic time
        "educations": [
            {
                "id": 0,
                "degree": "bachelor",
                "institution": "Auto University",
                "fieldOfStudy": "Software Testing",
                "description": "Auto generated education",
                "startDate": now_str,
                "endDate": end_40_str,
                "resumeId": 0
            }
        ],

        "languages": [
            {"language": "en", "level": "intermediate"},
            {"language": "vi", "level": "advanced"}
        ],

        "isActive": True,
        "contactInfo": {},

        "partTimePreference": {
            "id": 0,
            "minHoursPerWeek": 8,
            "maxHoursPerWeek": 40,
            "availableDays": ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"],
            "availableTimeSlots": ["MORNING", "AFTERNOON", "EVENING"],
            "preferredWorkType": "HYBRID",
            "preferredLocation": None,
            "maxTravelDistance": 0,
            "additionalNotes": "",
            "resumeId": 0,
            "isStudent": False,
            "studyMajor": ""
        },

        "detailedSchedule": {}
    }

    # === SEND REQUEST ===
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
    except requests.exceptions.RequestException as e:
        print("❌ Request failed:", e)
        sys.exit(2)

    print("Create resume status:", resp.status_code)

    try:
        data = resp.json()
        print(json.dumps(data, ensure_ascii=False, indent=2))
    except:
        print(resp.text)
        sys.exit(1)

    # ✅ FIX: Accept 200 or 201
    if resp.status_code not in (200, 201):
        sys.exit("❌ Create resume failed")

    # ✅ FIX: Extract resume_id correctly
    resume_id = data.get("data", {}).get("id")
    if not resume_id:
        sys.exit("❌ Cannot extract resume_id")

    # === SAVE RESUME ID ===
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump({"resume_id": resume_id}, f, indent=2)

    print(f"✅ Resume created & saved id: {resume_id}")


if __name__ == "__main__":
    main()
