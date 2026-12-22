@echo off
rem Drop a .blend file on this to put the model on the site.
node "%~dp0tools\add-model.mjs" "%~1"
pause
