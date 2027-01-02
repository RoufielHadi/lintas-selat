@echo off
cd /d "%~dp0"
if exist "..\build\Godot_v4.8-stable_win64.exe" (
    "..\build\Godot_v4.8-stable_win64.exe" --path .
) else (
    godot --path .
)
if errorlevel 1 pause
