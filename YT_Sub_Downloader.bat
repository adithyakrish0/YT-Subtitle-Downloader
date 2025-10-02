@echo off
cd /d "%~dp0"
echo Installing dependencies...
py -m pip install --upgrade yt-dlp
py -m pip install -r requirements.txt
echo Starting YouTube Subtitle Downloader...
py main.py
echo.
echo Press any key to exit...
pause >nul