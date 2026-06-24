@echo off
REM =====================================================
REM  AI Video Editor - One-Click Installer (Windows)
REM =====================================================
REM This script will:
REM   1. Create a virtual environment
REM   2. Install all dependencies
REM   3. Set up the project for first use
REM =====================================================

echo.
echo ========================================
echo    AI Video Editor - Installation
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH!
    echo.
    echo Please install Python 3.9 or higher from:
    echo https://www.python.org/downloads/
    echo.
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

echo ✓ Python found
python --version
echo.

REM Check if FFmpeg is installed
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo WARNING: FFmpeg is not installed or not in PATH!
    echo.
    echo FFmpeg is required for video processing.
    echo.
    echo To install FFmpeg on Windows:
    echo   Option 1: Download from https://www.gyan.dev/ffmpeg/builds/
    echo             Extract and add the 'bin' folder to your PATH
    echo   Option 2: Use Chocolatey: choco install ffmpeg
    echo   Option 3: Use Scoop: scoop install ffmpeg
    echo.
    echo You can install FFmpeg now, or skip and install later.
    choice /C YN /M "Continue installation anyway?"
    if errorlevel 2 (
        echo.
        echo Installation cancelled. Please install FFmpeg first.
        pause
        exit /b 1
    )
) else (
    echo ✓ FFmpeg found
)
echo.

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment already exists
)
echo.

REM Activate virtual environment and install dependencies
echo Installing dependencies...
echo This may take 5-10 minutes on first run...
echo.
call venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ========================================
    echo ERROR: Dependency installation failed!
    echo ========================================
    echo.
    echo Common solutions:
    echo   1. Run as Administrator
    echo   2. Check your internet connection
    echo   3. Try: pip install --upgrade pip setuptools wheel
    echo   4. Then retry: pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

echo.
echo ✓ Dependencies installed successfully
echo.

REM Create output directory
if not exist "output" mkdir output
echo ✓ Output directory created

echo.
echo ========================================
echo    Installation Complete!
echo ========================================
echo.
echo Next steps:
echo.
echo 1. Get your OpenAI API Key:
echo    Visit: https://platform.openai.com/api-keys
echo.
echo 2. Set your API Key (choose one):
echo    a) Permanent (recommended):
echo       set OPENAI_API_KEY=sk-your-key-here
echo       (Add to system environment variables for permanent storage)
echo.
echo    b) Temporary (for current session only):
echo       set OPENAI_API_KEY=sk-your-key-here
echo.
echo    c) Pass in command each time:
echo       --openai_api_key sk-your-key-here
echo.
echo 3. Run the AI Video Editor:
echo    venv\Scripts\activate
echo    python ai_video_editor.py --input_video your_video.mp4 --num_clips 3
echo.
echo    Or use the quick launcher:
echo    run_ai_editor.bat your_video.mp4 3
echo.
echo 4. Find your clips in the './output' folder!
echo.
echo For detailed instructions, see USER_GUIDE.md
echo.
echo ========================================
echo Need help? Check USER_GUIDE.md for troubleshooting
echo ========================================
echo.
pause
