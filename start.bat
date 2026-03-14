@echo off
REM Wildlife Detection System - Windows Startup Script

echo ============================================================
echo  WILDLIFE DETECTION SYSTEM - STARTUP
echo ============================================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment not found!
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Install dependencies if needed
if not exist "venv\Lib\site-packages\ultralytics" (
    echo Installing dependencies...
    pip install -r requirements.txt
    echo.
)

REM Download model if not exists
if not exist "models\yolov8n.pt" (
    echo Downloading YOLOv8 model...
    python models\download_model.py yolov8n.pt
    echo.
)

REM Initialize database
if not exist "instance\wildlife_detection.db" (
    echo Initializing database...
    python database\init_db.py --sample 20
    echo.
)

REM Validate configuration
echo Validating configuration...
python -c "from config import Config; warnings = Config.validate(); print('\n'.join(warnings)) if warnings else print('Configuration OK')"
echo.

echo ============================================================
echo  STARTING APPLICATION
echo ============================================================
echo.
echo Dashboard URL: http://localhost:5000
echo Press Ctrl+C to stop the application
echo.

REM Start Flask application
python app.py

pause
