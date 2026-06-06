@echo off
echo ====================================
echo  Screenshot to Code - Offline Tool
echo ====================================
echo.
echo Starting Python backend on port 8001...
start "Backend" cmd /k "cd backend && python main.py"

echo Waiting for backend to start...
timeout /t 3 /nobreak >nul

echo Starting frontend on port 5173...
start "Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ====================================
echo  Open: http://localhost:5173
echo ====================================
