import requests
import time
import subprocess
import sys
import json

BASE_URL = "http://localhost:8000"

def run_demo():
    print("=== Behaviour Drift Detector Demo ===")
    
    # 1. Generate Data
    print("\n[1] Generating Synthetic Data...")
    subprocess.run([sys.executable, "src/data/synthetic_generator.py", "--n_users", "5", "--weeks", "8"], check=True)
    
    # 2. Train Baseline
    print("\n[2] Training Baseline Models...")
    subprocess.run([sys.executable, "-m", "src.models.baseline.trainer"], check=True)
    
    # 3. Start API
    print("\n[3] Starting API Server...")
    api_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "api.server.app:app", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(5) # Wait for startup
    
    try:
        # 4. Get a user ID from generated data
        with open("demo/demo_data/users.json", "r") as f:
            users = json.load(f)
            target_user = users[0]["id"]
            
        print(f"\n[4] Testing Drift for User: {target_user}")
        
        # 5. Ingest a new message (Aggressive)
        print("   -> Ingesting aggressive message...")
        res = requests.post(f"{BASE_URL}/ingest/", json={
            "user_id": target_user,
            "content": "I hate everyone and this is stupid.",
            "source": "text"
        }, headers={"X-Consent-Token": "valid-token"})
        print(f"   Response: {res.json()}")
        
        # 6. Check Drift
        print("   -> Checking drift status...")
        res = requests.get(f"{BASE_URL}/drift/{target_user}", params={
            "text_sample": "I hate everyone and this is stupid."
        })
        drift_data = res.json()
        print(f"   Drift Result: {json.dumps(drift_data, indent=2)}")
        
        if drift_data.get("drift_result", {}).get("status") in ["warning", "critical"]:
            print("\n[SUCCESS] Drift detected correctly!")
        else:
            print("\n[WARNING] Drift not detected as expected (might be due to random baseline).")

    except Exception as e:
        print(f"\n[ERROR] Demo failed: {e}")
    finally:
        print("\n[7] Stopping API...")
        api_process.terminate()
        api_process.wait()

if __name__ == "__main__":
    run_demo()
