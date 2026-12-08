@echo off
rem Double-click this. It asks for the scene script, start frame, end frame and a name,
rem then renders in Blender, checks the speed, and makes an MP4 and a contact sheet.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_section.ps1" %*
echo.
pause
