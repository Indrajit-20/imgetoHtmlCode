#!/bin/bash
echo "===================================="
echo " Screenshot to Code - Offline Tool"
echo "===================================="
echo ""
echo "Starting Python backend on port 8001..."
cd backend && python main.py &
BACKEND_PID=$!

echo "Waiting for backend to start..."
sleep 3

echo "Starting frontend on port 5173..."
cd ../frontend && npm run dev &
FRONTEND_PID=$!

echo ""
echo "===================================="
echo " Open: http://localhost:5173"
echo "===================================="
echo ""
echo "Press Ctrl+C to stop both servers"

wait $BACKEND_PID $FRONTEND_PID
