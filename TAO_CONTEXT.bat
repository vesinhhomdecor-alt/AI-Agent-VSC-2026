@echo off
chcp 65001 >nul
echo ========================================================
echo SYSTEM CODE EXTRACTOR - AI STUDIO
echo ========================================================
echo.
echo Extracting Source Code to generate AI Context...
python export_context.py
echo.
pause
