import requests
import json
import os
import sys

# ===== PATH =====
TOKEN_FILE = r"C:\Users\Admin\Desktop\Flexin\flexin-admin-automation\config\token.json"
ID_FILE = os.path.join(os.path.dirname(__file__), "last_company_id.json")

# ===== LOAD TOKEN =====
def load_tokens():
    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Token file not found: {TOKEN_FILE}")
        sys.exit(1)

# ===== LOAD COMPANY ID =====
def load_company_id():
    if not os.path.exists(ID_FILE):
        print("last_company_id.json not found")
        sys.exit(1)

    with open(ID_FILE, "r", encoding="utf-8") as f:
        return json.load(f)["company_id"]

tokens = load_tokens()
employer_token = tokens["employer_token"]
company_id = load_company_id()

# ===== API =====
URL = f"https://api.flexin.dev/v1/mobile/companies/{company_id}"

HEADERS = {
    "Accept": "application/json",
    "Authorization": employer_token
}

# ===== REQUEST =====
response = requests.delete(URL, headers=HEADERS, timeout=30)

print("Delete status:", response.status_code)
try:
    print(json.dumps(response.json(), ensure_ascii=False, indent=2))
except:
    print(response.text)

# ===== CLEANUP FILE =====
if response.status_code == 200:
    print(f"Company {company_id} deleted successfully")

    try:
        os.remove(ID_FILE)
        print("last_company_id.json removed")
    except OSError as e:
        print("Failed to remove ID file:", e)
else:
    print("Delete company failed → ID file kept for debug")
    sys.exit(1)
