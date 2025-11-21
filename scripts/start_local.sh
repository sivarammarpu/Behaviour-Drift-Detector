#!/bin/bash
echo "Starting Behaviour Drift Detector..."

# Start API in background
uvicorn api.server.app:app --reload --port 8000 &
API_PID=$!

echo "API started on port 8000 (PID: $API_PID)"

# Start Dashboard (mock)
echo "Starting Web Dashboard..."
cd web-dashboard
# npm start & 
# DASH_PID=$!

echo "System running. Press Ctrl+C to stop."
wait $API_PID
