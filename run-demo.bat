@echo off
cd /d "%~dp0"
python -m unittest discover -s tests -v
if errorlevel 1 goto fail
python -m finqa.gate --variant compare
if errorlevel 1 goto fail
start "" "%~dp0artifacts\report.html"
echo.
echo Demo completed.
pause
exit /b 0
:fail
echo.
echo Failed. See output above.
pause
exit /b 1
