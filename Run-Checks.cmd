@echo off
setlocal
python -B -X utf8 "%~dp0run_ed_ii.py" checks
set "EDII_EXIT=%ERRORLEVEL%"
pause
exit /b %EDII_EXIT%
