@echo off
cd /d "%~dp0"
node tools\build.mjs --serve
if errorlevel 1 pause
