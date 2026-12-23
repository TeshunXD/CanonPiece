@echo off
cd /d "%~dp0"
rem To keep videos on another drive, remove "rem " from the next line and change the folder:
rem set "VIDEOS_DIR=D:\CanonPiece videos"
where node >nul 2>nul || (echo Install Node.js from https://nodejs.org first, then open this again. & pause & exit /b 1)
node server.mjs
pause
