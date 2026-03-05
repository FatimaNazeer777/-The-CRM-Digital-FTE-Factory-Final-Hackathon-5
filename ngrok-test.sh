#!/bin/bash
# ngrok-test.sh - Start the API server and expose it via ngrok for Twilio webhook testing

echo "Starting Customer Success FTE API server..."
echo ""

# Start the FastAPI server in the background
uvicorn api.main:app --reload --port 8000 &
SERVER_PID=$!

# Wait a moment for the server to start
sleep 2

echo ""
echo "Server started (PID: $SERVER_PID)"
echo ""
echo "Starting ngrok tunnel..."
echo ""

# Start ngrok to expose port 8000
ngrok http 8000

# Cleanup on exit
cleanup() {
    echo ""
    echo "Stopping server..."
    kill $SERVER_PID 2>/dev/null
    echo "Done."
}

trap cleanup EXIT
