import sys
import subprocess

venv_python = sys.executable  # This will give the current venv's Python
subprocess.Popen([venv_python, "process_attendance.py"])



if __name__ == "__main__":
    try:
        print("🚀 Starting Schedule Capture and Attendance Processor...")
        capture_proc = subprocess.Popen(["python", "schedule_capture.py"])
        process_proc = subprocess.Popen(["python", "process_attendance.py"])

        capture_proc.wait()
        process_proc.wait()
        print("✅ All tasks completed.")
    except Exception as e:
        print(f"❌ Error: {e}")
