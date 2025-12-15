#!/usr/bin/env python3
import subprocess
import sys
import os

# Ép console dùng UTF-8 để tránh lỗi khi in tiếng Việt hoặc ký tự đặc biệt
sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = r"C:\Users\Admin\Desktop\Flexin\flexin-api"

# ===== DELETE SCRIPTS =====
DELETE_COMPANY_SCRIPT = os.path.join(BASE_DIR, "companies", "delete_companies.py")
DELETE_EMP_POST_SCRIPT = os.path.join(BASE_DIR, "post", "delete_emp_post.py")
DELETE_JS_POST_SCRIPT = os.path.join(BASE_DIR, "post", "delete_js_post.py")
DELETE_RESUME_SCRIPT = os.path.join(BASE_DIR, "resume", "delete_resume.py")


def run_script(script_path, name):
    print(f"\n--- RUN: {name} ---")

    if not os.path.exists(script_path):
        print(f"Skip (not found): {script_path}")
        return

    result = subprocess.run(
        ["python", script_path],
        capture_output=True,
        text=True
    )

    if result.stdout:
        print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        print(f"FAILED: {name}")
    else:
        print(f"DONE: {name}")


def main():
    print("START CLEANUP SAMPLE DATA")

    # Thứ tự nên xóa
    run_script(DELETE_EMP_POST_SCRIPT, "DELETE EMPLOYER POST")
    run_script(DELETE_JS_POST_SCRIPT, "DELETE JOB SEEKER POST")
    run_script(DELETE_RESUME_SCRIPT, "DELETE RESUME")
    run_script(DELETE_COMPANY_SCRIPT, "DELETE COMPANY")

    print("\nCLEANUP FINISHED")


if __name__ == "__main__":
    main()
