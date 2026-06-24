#!/bin/bash
# =====================================================
#  AI Video Editor - One-Click Installer (macOS/Linux)
# =====================================================
# This script will:
#   1. Check system requirements
#   2. Create a virtual environment
#   3. Install all dependencies
#   4. Set up the project for first use
# =====================================================

echo ""
echo "========================================"
echo "   AI Video Editor - Installation      "
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed!"
    echo ""
    echo "Please install Python 3.9 or higher:"
    echo "  macOS: brew install python@3.9"
    echo "  Ubuntu/Debian: sudo apt install python3 python3-pip python3-venv"
    echo "  Fedora/RHEL: sudo dnf install python3 python3-pip"
    exit 1
fi

echo "✓ Python found"
python3 --version
echo ""

# Check if FFmpeg is installed
if ! command -v ffmpeg &> /dev/null; then
    echo "WARNING: FFmpeg is not installed!"
    echo ""
    echo "FFmpeg is required for video processing."
    echo ""
    echo "To install FFmpeg:"
    echo "  macOS: brew install ffmpeg"
    echo "  Ubuntu/Debian: sudo apt install ffmpeg"
    echo "  Fedora/RHEL: sudo dnf install ffmpeg"
    echo "  Arch: sudo pacman -S ffmpeg"
    echo ""
    read -p "Continue installation anyway? (y/n): " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo ""
        echo "Installation cancelled. Please install FFmpeg first."
        exit 1
    fi
else
    echo "✓ FFmpeg found"
fi
echo ""

# Check if git is available (optional, for model downloads)
if ! command -v git &> /dev/null; then
    echo "Note: Git is not installed. Model downloads may be slower."
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi
echo ""

# Activate virtual environment and install dependencies
echo "Installing dependencies..."
echo "This may take 5-10 minutes on first run..."
echo ""

source venv/bin/activate

# Upgrade pip
python -m pip install --upgrade pip

# Install requirements
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo ""
    echo "========================================"
    echo "ERROR: Dependency installation failed!"
    echo "========================================"
    echo ""
    echo "Common solutions:"
    echo "  1. Install system dependencies:"
    echo "     macOS: xcode-select --install"
    echo "     Ubuntu/Debian: sudo apt install build-essential python3-dev"
    echo "  2. Check your internet connection"
    echo "  3. Try: pip install --upgrade pip setuptools wheel"
    echo "  4. Then retry: pip install -r requirements.txt"
    echo ""
    exit 1
fi

echo ""
echo "✓ Dependencies installed successfully"
echo ""

# Create output directory
mkdir -p output
echo "✓ Output directory created"

echo ""
echo "========================================"
echo "   Installation Complete!              "
echo "========================================"
echo ""
echo "Next steps:"
echo ""
echo "1. Get your OpenAI API Key:"
echo "   Visit: https://platform.openai.com/api-keys"
echo ""
echo "2. Set your API Key (choose one):"
echo "   a) Permanent (recommended):"
echo "      Add to ~/.bashrc, ~/.zshrc, or ~/.profile:"
echo "      export OPENAI_API_KEY=sk-your-key-here"
echo ""
echo "   b) Temporary (for current session only):"
echo "      export OPENAI_API_KEY=sk-your-key-here"
echo ""
echo "   c) Pass in command each time:"
echo "      --openai_api_key sk-your-key-here"
echo ""
echo "3. Run the AI Video Editor:"
echo "   source venv/bin/activate"
echo "   python ai_video_editor.py --input_video your_video.mp4 --num_clips 3"
echo ""
echo "   Or use the quick launcher:"
echo "   ./run_ai_editor.sh your_video.mp4 3"
echo ""
echo "4. Find your clips in the './output' folder!"
echo ""
echo "For detailed instructions, see USER_GUIDE.md"
echo ""
echo "========================================"
echo "Need help? Check USER_GUIDE.md for troubleshooting"
echo "========================================"
echo ""
