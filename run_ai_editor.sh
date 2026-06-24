#!/bin/bash
# =====================================================
#  AI Video Editor - Quick Launcher (macOS/Linux)
# =====================================================
# Usage: ./run_ai_editor.sh <video_file.mp4> [number_of_clips]
# Example: ./run_ai_editor.sh my_video.mp4 5
# =====================================================

echo "========================================"
echo "   AI Video Editor - Viral Clip Maker  "
echo "========================================"
echo ""

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR" || exit 1

# Check if virtual environment exists
if [ ! -f "venv/bin/activate" ]; then
    echo "ERROR: Virtual environment not found!"
    echo ""
    echo "Please run install.sh first to set up the project:"
    echo "  ./install.sh"
    echo ""
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if OpenAI API key is set
if [ -z "$OPENAI_API_KEY" ]; then
    echo "ERROR: OpenAI API key not found!"
    echo ""
    echo "Please set your API key using one of these methods:"
    echo ""
    echo "Method 1 - Set in current session:"
    echo "  export OPENAI_API_KEY=sk-your-api-key-here"
    echo ""
    echo "Method 2 - Set permanently (add to ~/.bashrc or ~/.zshrc):"
    echo "  echo 'export OPENAI_API_KEY=sk-your-api-key-here' >> ~/.bashrc"
    echo "  source ~/.bashrc"
    echo ""
    echo "Get your API key at: https://platform.openai.com/api-keys"
    echo ""
    exit 1
fi

# Mask the API key for display
MASKED_KEY="${OPENAI_API_KEY:0:8}..."

# Check if input video is provided
if [ -z "$1" ]; then
    echo "Usage: ./run_ai_editor.sh <video_file.mp4> [number_of_clips]"
    echo ""
    echo "Examples:"
    echo "  ./run_ai_editor.sh my_video.mp4"
    echo "  ./run_ai_editor.sh podcast.mp4 5"
    echo "  ./run_ai_editor.sh interview.mov 3"
    echo ""
    echo "Current API key: $MASKED_KEY (configured)"
    echo ""
    exit 1
fi

INPUT_VIDEO="$1"
NUM_CLIPS="${2:-3}"

# Validate input file exists
if [ ! -f "$INPUT_VIDEO" ]; then
    echo "ERROR: Input file not found: $INPUT_VIDEO"
    echo ""
    echo "Please check the file path and try again."
    echo ""
    exit 1
fi

# Create output directory if it doesn't exist
mkdir -p output

echo "Starting AI Video Editor..."
echo "========================================"
echo "Input Video: $INPUT_VIDEO"
echo "Number of Clips: $NUM_CLIPS"
echo "Output Directory: ./output"
echo "API Key: $MASKED_KEY"
echo "========================================"
echo ""
echo "This process will:"
echo "  1. Transcribe the video (Indonesian)"
echo "  2. Find viral hooks using AI"
echo "  3. Auto-reframe to 9:16 vertical format"
echo "  4. Generate styled subtitles"
echo "  5. Render final clips"
echo ""
echo "Processing time: ~2-5 minutes per minute of video"
echo "(First run downloads ML models - may take longer)"
echo ""
echo "Press Ctrl+C to cancel, or wait for completion..."
echo ""

# Run the AI Video Editor
python ai_video_editor.py --input_video "$INPUT_VIDEO" --num_clips "$NUM_CLIPS" --output_dir ./output
EXIT_CODE=$?

echo ""
if [ $EXIT_CODE -ne 0 ]; then
    echo "========================================"
    echo "Processing completed with errors"
    echo "========================================"
    echo ""
    echo "Check the error messages above for details."
    echo "Common issues:"
    echo "  - Invalid API key"
    echo "  - FFmpeg not installed"
    echo "  - Input video format not supported"
    echo "  - Insufficient disk space"
    echo ""
    echo "See USER_GUIDE.md for troubleshooting."
    echo ""
else
    echo "========================================"
    echo "   Processing Complete! ✓"
    echo "========================================"
    echo ""
    echo "Your clips are ready in the './output' folder:"
    echo ""
    ls -1 output/*_final.mp4 2>/dev/null | while read file; do
        echo "  ✓ $(basename "$file")"
    done
    echo ""
    echo "Next steps:"
    echo "  - Review your clips"
    echo "  - Edit subtitles if needed (.ass files included)"
    echo "  - Upload to TikTok, Reels, YouTube Shorts!"
    echo ""
    echo "========================================"
    echo "Made with ❤️ by AI Video Editor"
    echo "========================================"
fi
