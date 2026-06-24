========================================
   AI VIDEO EDITOR - QUICK START GUIDE
========================================

Welcome! This tool transforms your 16:9 videos into viral 9:16 short-form clips automatically.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📦 INSTALLATION (First Time Only)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

WINDOWS:
  Double-click: install.bat
  
  Or manually:
  1. Open Command Prompt in this folder
  2. Run: install.bat
  3. Wait for installation to complete (~5-10 minutes)

MACOS/LINUX:
  1. Open Terminal in this folder
  2. Run: chmod +x install.sh
  3. Run: ./install.sh
  4. Wait for installation to complete (~5-10 minutes)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔑 GET YOUR API KEY (Required)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Visit: https://platform.openai.com/api-keys
2. Sign up or log in to your OpenAI account
3. Click "Create new secret key"
4. Copy the key (starts with "sk-...")
5. IMPORTANT: Save it securely, you can only see it once!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
▶️ HOW TO USE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

METHOD 1 - Quick Launcher (Recommended):

  WINDOWS:
    run_ai_editor.bat your_video.mp4 3
    
  MACOS/LINUX:
    ./run_ai_editor.sh your_video.mp4 3

METHOD 2 - Direct Python:

  # Set API key first:
  WINDOWS: set OPENAI_API_KEY=sk-your-key-here
  MACOS/LINUX: export OPENAI_API_KEY=sk-your-key-here
  
  # Activate virtual environment:
  WINDOWS: venv\Scripts\activate
  MACOS/LINUX: source venv/bin/activate
  
  # Run the editor:
  python ai_video_editor.py --input_video your_video.mp4 --num_clips 3

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 COMMAND OPTIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

--input_video    Path to your video file (required)
--output_dir     Where to save clips (default: ./output)
--num_clips      Number of clips to generate (default: 3)
--openai_api_key Your API key (or set environment variable)
--verbose        Show detailed logs
--keep_temp      Keep temporary files after processing

EXAMPLES:

  Generate 5 clips:
    python ai_video_editor.py --input_video video.mp4 --num_clips 5
  
  Custom output folder:
    python ai_video_editor.py --input_video video.mp4 --output_dir ./my_clips
  
  With verbose logging:
    python ai_video_editor.py --input_video video.mp4 --verbose

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📁 OUTPUT FILES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

After processing, check the './output' folder for:

  clip_1_final.mp4          ← Your first viral clip!
  clip_1_subtitles.ass       ← Subtitle file (editable)
  clip_2_final.mp4          ← Second clip
  clip_2_subtitles.ass       ← Subtitle file
  ...and so on
  
  transcript.json           ← Full transcript
  hooks_analysis.json       ← Why these clips were chosen

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⏱️ PROCESSING TIME
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  • ~2-5 minutes per minute of source video
  • First run downloads ML models (adds ~5 minutes)
  • NVIDIA GPU = 2x faster
  • Depends on video length and number of clips

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💰 COST ESTIMATE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  • Transcription: FREE (runs locally)
  • Face Detection: FREE (runs locally)
  • OpenAI API: ~$0.01-0.03 per clip
  • FFmpeg: FREE
  
  Example: 10 clips ≈ $0.10-0.30 total

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🐛 TROUBLESHOOTING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ERROR: "FFmpeg not found"
  → Install FFmpeg:
    Windows: Download from gyan.dev/ffmpeg/builds
    macOS: brew install ffmpeg
    Linux: sudo apt install ffmpeg

ERROR: "Invalid API key"
  → Check your key is correct
  → Ensure you have billing set up on OpenAI
  → Verify GPT-4o access

ERROR: "Module not found"
  → Activate virtual environment first
  → Re-run: pip install -r requirements.txt

ERROR: "No faces detected"
  → Normal for some clips (uses center crop fallback)
  → Ensure good lighting in source video

See USER_GUIDE.md for complete troubleshooting.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📚 ADDITIONAL RESOURCES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  USER_GUIDE.md    → Complete user manual
  requirements.txt → List of dependencies
  build_exe.py     → Create standalone .exe

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎉 READY TO CREATE VIRAL CLIPS!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Questions? Check USER_GUIDE.md or visit:
  • OpenAI Docs: platform.openai.com/docs
  • FFmpeg Docs: ffmpeg.org/documentation.html

Happy editing! 🚀
