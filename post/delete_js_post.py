import requests
import json
import os
import sys

# ===== CONFIG =====
TOKEN_FILE = r"C:\Users\Admin\Desktop\Flexin\flexin-admin-automation\config\token.json"
ID_FILE = r"C:\Users\Admin\Desktop\Flexin\flexin-api\post\last_job_seeker_post_id.json"
BASE_URL = "https://api.flexin.dev/v1/mobile/job-seeker-posts"

# ===== LOAD TOKEN =====
def load_tokens():
    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print("Token file not found")
        sys.exit(1)

# ===== LOAD POST ID =====
def load_post_id():
    if not os.path.exists(ID_FILE):
        print("Job seeker post ID file not found")
        sys.exit(1)

    with open(ID_FILE, "r", encoding="utf-8") as f:
        return json.load(f)["post_id"]

# ===== MAIN =====
tokens = load_tokens()
job_seeker_token = tokens["job_seeker_token"]

post_id = load_post_id()
url = f"{BASE_URL}/{post_id}"

headers = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Authorization": f"{job_seeker_token}"
}

response = requests.delete(url, headers=headers)

print("Delete status:", response.status_code)
try:
    print(json.dumps(response.json(), ensure_ascii=False, indent=2))
except:
    print(response.text)

# ===== REMOVE ID FILE AFTER DELETE =====
if response.status_code in (200, 204):
    os.remove(ID_FILE)
    print(f"Job seeker post {post_id} deleted")
    print("ID file removed:", ID_FILE)
else:
    print("Delete job seeker post failed")
