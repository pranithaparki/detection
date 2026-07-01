#!/usr/bin/env python3
"""
Startup script for Fake Profile Detection System
Launches both Backend API and Streamlit Frontend
"""
import os
import sys
import subprocess
import time
import signal
import threading

ROOT = os.path.dirname(os.path.abspath(__file__))
BACKEND_PORT = 8000
FRONTEND_PORT = 8501

processes = []

def start_backend():
    print(f"🚀 Starting Backend API on http://localhost:{BACKEND_PORT}")
    env = os.environ.copy()
    env["PYTHONPATH"] = ROOT
    try:
        # Try FastAPI/uvicorn first
        p = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "backend.main:app",
             "--host", "0.0.0.0", "--port", str(BACKEND_PORT), "--reload"],
            cwd=ROOT, env=env,
        )
    except Exception:
        # Fallback to plain HTTP
        p = subprocess.Popen(
            [sys.executable, os.path.join(ROOT, "backend", "main.py")],
            cwd=ROOT, env=env,
        )
    processes.append(p)
    return p

def start_frontend():
    time.sleep(2)  # Wait for backend
    print(f"🎨 Starting Streamlit UI on http://localhost:{FRONTEND_PORT}")
    env = os.environ.copy()
    env["PYTHONPATH"] = ROOT
    p = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run",
         os.path.join(ROOT, "frontend", "streamlit_app.py"),
         "--server.port", str(FRONTEND_PORT),
         "--server.headless", "true",
         "--theme.base", "dark",
         "--theme.backgroundColor", "#0a0e1a",
         "--theme.primaryColor", "#63b3ed",
         "--theme.secondaryBackgroundColor", "#1a1f3a",
         "--theme.textColor", "#e2e8f0",
         ],
        cwd=ROOT, env=env,
    )
    processes.append(p)
    return p

def shutdown(sig, frame):
    print("\n🛑 Shutting down...")
    for p in processes:
        p.terminate()
    sys.exit(0)

if __name__ == "__main__":
    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    print("=" * 60)
    print("  🔍 Fake Profile Detection System")
    print("=" * 60)

    # Train models if not already
    models_dir = os.path.join(ROOT, "models")
    if not os.path.exists(os.path.join(models_dir, "rf_instagram.pkl")):
        print("🔄 Training models for first time...")
        env = os.environ.copy()
        env["PYTHONPATH"] = ROOT
        subprocess.run([sys.executable, os.path.join(ROOT, "backend", "model.py")], cwd=ROOT, env=env)

    t_backend = threading.Thread(target=start_backend, daemon=False)
    t_frontend = threading.Thread(target=start_frontend, daemon=False)

    t_backend.start()
    t_frontend.start()

    print(f"\n✅ System ready!")
    print(f"   Frontend: http://localhost:{FRONTEND_PORT}")
    print(f"   Backend:  http://localhost:{BACKEND_PORT}")
    print(f"   API Docs: http://localhost:{BACKEND_PORT}/docs")
    print("\nPress Ctrl+C to stop.\n")

    for p in processes:
        try:
            p.wait()
        except Exception:
            pass
