# 🎬 AI Video Editor - User Guide

A complete guide to using the Autonomous AI Video Editor that transforms 16:9 videos into viral 9:16 short-form content.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation Options](#installation-options)
3. [Quick Start](#quick-start)
4. [Detailed Usage](#detailed-usage)
5. [Building an Executable (.exe)](#building-an-executable)
6. [Troubleshooting](#troubleshooting)
7. [FAQ](#faq)

---

## 🔧 Prerequisites

Before you begin, ensure you have:

### Required Software
- **Python 3.9 or higher** (Download from [python.org](https://www.python.org/downloads/))
- **FFmpeg** installed and added to your system PATH
  - Windows: Download from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) or use `choco install ffmpeg`
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg` or `sudo yum install ffmpeg`

### Required API Keys
- **OpenAI API Key** with access to GPT-4o
  - Get one at [platform.openai.com](https://platform.openai.com/api-keys)

### Hardware Recommendations
- **GPU**: NVIDIA GPU with 8GB+ VRAM recommended (for faster Whisper transcription)
- **RAM**: 16GB minimum, 32GB recommended
- **Storage**: At least 10GB free space for models and temporary files

---

## 💻 Installation Options

### Option A: Standard Python Installation (Recommended for Development)

#### Step 1: Clone or Download the Project

```bash
# If you have the code in a git repo
git clone <your-repo-url>
cd ai-video-editor

# Or if you just have the files, create a folder
mkdir ai-video-editor
cd ai-video-editor
# Copy ai_video_editor.py and requirements.txt here
```

#### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

> ⚠️ **Note**: First run will download ML models (~3GB for Whisper large-v3, ~150MB for YOLOv8). This happens automatically.

#### Step 4: Set Your OpenAI API Key

```bash
# Windows (Command Prompt)
set OPENAI_API_KEY=your-api-key-here

# Windows (PowerShell)
$env:OPENAI_API_KEY="your-api-key-here"

# macOS/Linux
export OPENAI_API_KEY="your-api-key-here"
```

Or pass it directly in the command (see below).

---

### Option B: One-Click Installer Script

Create a file named `install.bat` (Windows) or `install.sh` (macOS/Linux):

#### Windows (`install.bat`):
```batch
@echo off
echo Installing AI Video Editor...
python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt
echo.
echo Installation complete!
echo.
echo Next steps:
echo 1. Activate: venv\Scripts\activate
echo 2. Set API key: set OPENAI_API_KEY=your-key
echo 3. Run: python ai_video_editor.py --input_video your_video.mp4
pause
```

#### macOS/Linux (`install.sh`):
```bash
#!/bin/bash
echo "Installing AI Video Editor..."
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo ""
echo "Installation complete!"
echo ""
echo "Next steps:"
echo "1. Activate: source venv/bin/activate"
echo "2. Set API key: export OPENAI_API_KEY=your-key"
echo "3. Run: python ai_video_editor.py --input_video your_video.mp4"
```

Make it executable and run:
```bash
chmod +x install.sh
./install.sh
```

---

## 🚀 Quick Start

### Basic Usage (3 clips, default settings)

```bash
# Make sure virtual environment is activated
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Set API key (if not already set)
export OPENAI_API_KEY="sk-..."  # macOS/Linux
# OR
set OPENAI_API_KEY=sk-...        # Windows

# Run the editor
python ai_video_editor.py --input_video my_video.mp4 --output_dir ./output
```

### Custom Number of Clips

```bash
python ai_video_editor.py --input_video my_video.mp4 --output_dir ./output --num_clips 5
```

### With API Key in Command

```bash
python ai_video_editor.py --input_video my_video.mp4 --output_dir ./output --num_clips 3 --openai_api_key sk-your-key-here
```

---

## 📖 Detailed Usage

### Command-Line Arguments

| Argument | Description | Default | Required |
|----------|-------------|---------|----------|
| `--input_video` | Path to input MP4 file (16:9, 1080p recommended) | - | ✅ Yes |
| `--output_dir` | Directory to save output clips | `./ai_output` | ❌ No |
| `--num_clips` | Number of viral clips to generate | `3` | ❌ No |
| `--openai_api_key` | OpenAI API key (or set OPENAI_API_KEY env var) | - | ❌ No |
| `--keep_temp` | Keep temporary files after processing | `False` | ❌ No |
| `--verbose` | Show detailed processing logs | `False` | ❌ No |

### Examples

#### Example 1: Generate 5 clips from a podcast
```bash
python ai_video_editor.py \
  --input_video podcast_episode.mp4 \
  --output_dir ./podcast_clips \
  --num_clips 5
```

#### Example 2: Process with verbose logging
```bash
python ai_video_editor.py \
  --input_video interview.mp4 \
  --output_dir ./interview_highlights \
  --num_clips 3 \
  --verbose
```

#### Example 3: Keep all temporary files for debugging
```bash
python ai_video_editor.py \
  --input_video raw_footage.mp4 \
  --output_dir ./final_clips \
  --num_clips 4 \
  --keep_temp \
  --verbose
```

### Output Structure

After processing, your output directory will contain:

```
output_dir/
├── clip_1_final.mp4          # Final 9:16 video clip 1
├── clip_1_subtitles.ass      # Subtitle file for clip 1
├── clip_2_final.mp4          # Final 9:16 video clip 2
├── clip_2_subtitles.ass      # Subtitle file for clip 2
├── clip_3_final.mp4          # Final 9:16 video clip 3
├── clip_3_subtitles.ass      # Subtitle file for clip 3
├── transcript.json           # Full transcript with timestamps
└── hooks_analysis.json       # Detected viral hooks with reasoning
```

---

## 📦 Building an Executable (.exe)

For distribution to non-technical users, you can create a standalone executable.

### Step 1: Install PyInstaller

```bash
pip install pyinstaller
```

### Step 2: Create Build Script

Create a file named `build_exe.py`:

```python
import PyInstaller.__main__
import os

PyInstaller.__main__.run([
    'ai_video_editor.py',
    '--name=AI_Video_Editor',
    '--onefile',
    '--console',
    '--add-data=requirements.txt;.',
    '--hidden-import=faster_whisper',
    '--hidden-import=ultralytics',
    '--hidden-import=openai',
    '--hidden-import=json_repair',
    '--icon=icon.ico',  # Optional: add your icon
    '--clean',
])
```

### Step 3: Build the Executable

```bash
python build_exe.py
```

The executable will be created in the `dist/` folder:
- Windows: `dist/AI_Video_Editor.exe`
- macOS: `dist/AI_Video_Editor`
- Linux: `dist/AI_Video_Editor`

### Step 4: Create a User-Friendly Launcher

#### Windows Batch File (`run_ai_editor.bat`):

```batch
@echo off
echo ========================================
echo    AI Video Editor - Viral Clip Maker
echo ========================================
echo.

REM Check if OpenAI API key is set
if "%OPENAI_API_KEY%"=="" (
    echo ERROR: OpenAI API key not found!
    echo.
    echo Please set your API key:
    echo   set OPENAI_API_KEY=your-api-key-here
    echo.
    echo Or get one at: https://platform.openai.com/api-keys
    echo.
    pause
    exit /b 1
)

REM Check if input video is provided
if "%~1"=="" (
    echo Usage: run_ai_editor.bat ^<video_file.mp4^> [number_of_clips]
    echo.
    echo Example: run_ai_editor.bat my_video.mp4 5
    echo.
    echo Current API key: %OPENAI_API_KEY:~0,10%... (hidden)
    pause
    exit /b 1
)

set INPUT_VIDEO=%~1
set NUM_CLIPS=%~2
if "%NUM_CLIPS%"=="" set NUM_CLIPS=3

echo Starting AI Video Editor...
echo Input: %INPUT_VIDEO%
echo Clips: %NUM_CLIPS%
echo.

AI_Video_Editor.exe --input_video "%INPUT_VIDEO%" --num_clips %NUM_CLIPS% --output_dir ./output

echo.
echo ========================================
echo Processing complete!
echo Check the './output' folder for your clips.
echo ========================================
pause
```

#### macOS/Linux Shell Script (`run_ai_editor.sh`):

```bash
#!/bin/bash

echo "========================================"
echo "   AI Video Editor - Viral Clip Maker  "
echo "========================================"
echo ""

# Check if OpenAI API key is set
if [ -z "$OPENAI_API_KEY" ]; then
    echo "ERROR: OpenAI API key not found!"
    echo ""
    echo "Please set your API key:"
    echo "  export OPENAI_API_KEY=your-api-key-here"
    echo ""
    echo "Or get one at: https://platform.openai.com/api-keys"
    exit 1
fi

# Check if input video is provided
if [ -z "$1" ]; then
    echo "Usage: ./run_ai_editor.sh <video_file.mp4> [number_of_clips]"
    echo ""
    echo "Example: ./run_ai_editor.sh my_video.mp4 5"
    exit 1
fi

INPUT_VIDEO="$1"
NUM_CLIPS="${2:-3}"

echo "Starting AI Video Editor..."
echo "Input: $INPUT_VIDEO"
echo "Clips: $NUM_CLIPS"
echo ""

./AI_Video_Editor --input_video "$INPUT_VIDEO" --num_clips "$NUM_CLIPS" --output_dir ./output

echo ""
echo "========================================"
echo "Processing complete!"
echo "Check the './output' folder for your clips."
echo "========================================"
```

Make it executable:
```bash
chmod +x run_ai_editor.sh
```

### Step 5: Distribute

Create a ZIP file containing:
- The executable (`AI_Video_Editor.exe` or `AI_Video_Editor`)
- The launcher script (`run_ai_editor.bat` or `run_ai_editor.sh`)
- A `README.txt` with simple instructions
- (Optional) A sample video for testing

**Sample README.txt:**
```
AI Video Editor - Quick Start
=============================

1. Get an OpenAI API Key:
   Visit: https://platform.openai.com/api-keys
   Copy your key

2. Set Your API Key:
   Windows: set OPENAI_API_KEY=your-key-here
   Mac/Linux: export OPENAI_API_KEY=your-key-here

3. Run the Editor:
   Windows: run_ai_editor.bat your_video.mp4 5
   Mac/Linux: ./run_ai_editor.sh your_video.mp4 5

4. Find Your Clips:
   Check the './output' folder!

Need help? See the full guide in USER_GUIDE.md
```

---

## 🐛 Troubleshooting

### Common Issues

#### 1. "ModuleNotFoundError: No module named 'faster_whisper'"
**Solution**: Ensure virtual environment is activated and dependencies are installed:
```bash
pip install -r requirements.txt
```

#### 2. "ffmpeg not found" or "ffmpeg is not recognized"
**Solution**: Install FFmpeg and add to PATH:
- Windows: Download from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/), extract, add `bin` folder to PATH
- macOS: `brew install ffmpeg`
- Linux: `sudo apt install ffmpeg`

Verify installation:
```bash
ffmpeg -version
```

#### 3. "OpenAI API error: Invalid API key"
**Solution**: 
- Check your API key is correct
- Ensure you have credits/billing set up on OpenAI
- Verify GPT-4o access (some accounts need upgrade)

#### 4. "CUDA out of memory" or slow processing
**Solution**: 
- Close other GPU-intensive applications
- Reduce video resolution before processing
- Use CPU-only mode (slower but works):
  ```bash
  # Edit ai_video_editor.py, change device="cuda" to device="cpu"
  ```

#### 5. "No faces detected" warnings
**Solution**: This is normal for some clips. The system falls back to center crop. For better results:
- Ensure good lighting in source video
- Faces should be reasonably visible
- Avoid very dark or obscured footage

#### 6. JSON parsing errors from LLM
**Solution**: The code includes automatic repair, but if issues persist:
- Check your internet connection
- Try reducing `--num_clips`
- Update to latest OpenAI package: `pip install --upgrade openai`

#### 7. Executable won't start
**Solution**: 
- Run from command line to see error messages
- Ensure all dependencies are included in build
- Try rebuilding with `--clean` flag
- Check antivirus isn't blocking the executable

---

## ❓ FAQ

### Q: How long does processing take?
**A**: Typically 2-5 minutes per minute of source video, depending on:
- GPU availability (NVIDIA GPU = 2x faster)
- Number of clips requested
- Video length and complexity

### Q: What video formats are supported?
**A**: Any format supported by FFmpeg (MP4, MOV, AVI, MKV, etc.). Best results with H.264 encoded MP4.

### Q: Can I process videos longer than 1 hour?
**A**: Yes, but consider:
- Longer processing time
- Higher API costs (more tokens)
- May want to split into segments first

### Q: How much does it cost to run?
**A**: Costs depend on:
- **Whisper**: Free (runs locally)
- **YOLO**: Free (runs locally)
- **OpenAI API**: ~$0.01-0.03 per clip (GPT-4o pricing)
- **FFmpeg**: Free

Example: 10 clips ≈ $0.10-0.30 in API costs

### Q: Can I customize the subtitle style?
**A**: Yes! Edit the `SubtitleStylist` class in `ai_video_editor.py`:
- Font family
- Font size
- Colors
- Outline thickness
- Position

### Q: Does it work offline?
**A**: Partially. Transcription and face detection work offline (after initial model download). LLM features (hook finding, subtitle styling) require internet for OpenAI API.

### Q: Can I use a different LLM?
**A**: Yes! Modify the `HookFinder` and `SubtitleStylist` classes to use:
- Anthropic Claude
- Google Gemini
- Local LLM (Ollama, LM Studio)
- Adjust the API calls accordingly

### Q: My output video is blurry
**A**: Ensure:
- Source video is 1080p or higher
- FFmpeg is using correct encoding settings
- Check `VideoRenderer` class bitrate settings (default: 5000k)

---

## 📞 Support & Resources

- **GitHub Issues**: Report bugs and request features
- **OpenAI Documentation**: [platform.openai.com/docs](https://platform.openai.com/docs)
- **FFmpeg Documentation**: [ffmpeg.org/documentation.html](https://ffmpeg.org/documentation.html)
- **Faster-Whisper**: [github.com/guillaumekln/faster-whisper](https://github.com/guillaumekln/faster-whisper)
- **Ultralytics YOLO**: [docs.ultralytics.com](https://docs.ultralytics.com)

---

## 📄 License

This project is provided as-is for educational and commercial use. Ensure compliance with:
- OpenAI Terms of Service
- Content licensing for source videos
- Local copyright laws

---

## 🎉 Happy Editing!

Transform your long-form content into viral short-form clips with AI! 🚀

For questions or suggestions, feel free to reach out.
