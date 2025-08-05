@echo off
echo Starting PATHCAM...

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Run the application
python main.py

pause 