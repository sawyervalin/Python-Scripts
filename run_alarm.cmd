@echo off
cd /d "C:\Users\thesv\Python Scripts"
call ".venv\Scripts\activate.bat"
REM log folder
if not exist "logs" mkdir "logs"
REM run and capture output
".venv\Scripts\python.exe" "alarm_from_calendar.py" >> "logs\last_run.log" 2>&1
