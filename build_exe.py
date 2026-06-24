"""
Build script to create a standalone executable of the AI Video Editor.
Run this after installing all dependencies.

Usage:
    python build_exe.py

Output:
    dist/AI_Video_Editor.exe (Windows)
    dist/AI_Video_Editor (macOS/Linux)
"""

import PyInstaller.__main__
import os
import sys

def build_executable():
    """Build the standalone executable using PyInstaller."""
    
    print("=" * 60)
    print("Building AI Video Editor Executable")
    print("=" * 60)
    print()
    
    # Define PyInstaller arguments
    args = [
        'ai_video_editor.py',
        '--name=AI_Video_Editor',
        '--onefile',
        '--console',
        '--hidden-import=faster_whisper',
        '--hidden-import=ultralytics',
        '--hidden-import=openai',
        '--hidden-import=json_repair',
        '--hidden-import=ffmpeg_python',
        '--hidden-import=tiktoken',
        '--hidden-import=prompt_toolkit',
        '--clean',
        '--noconfirm',
    ]
    
    # Add icon if it exists
    icon_paths = ['icon.ico', 'icon.png', 'resources/icon.ico', 'resources/icon.png']
    for icon_path in icon_paths:
        if os.path.exists(icon_path):
            args.append(f'--icon={icon_path}')
            print(f"✓ Using icon: {icon_path}")
            break
    
    # Platform-specific data files
    if os.path.exists('requirements.txt'):
        if sys.platform == 'win32':
            args.append('--add-data=requirements.txt;.')
        else:
            args.append('--add-data=requirements.txt:.')
        print("✓ Added requirements.txt")
    
    print()
    print("Running PyInstaller...")
    print()
    
    try:
        PyInstaller.__main__.run(args)
        
        print()
        print("=" * 60)
        print("Build Complete!")
        print("=" * 60)
        print()
        
        # Check output location
        if sys.platform == 'win32':
            exe_path = os.path.join('dist', 'AI_Video_Editor.exe')
        else:
            exe_path = os.path.join('dist', 'AI_Video_Editor')
        
        if os.path.exists(exe_path):
            print(f"✓ Executable created: {exe_path}")
            print(f"✓ Size: {os.path.getsize(exe_path) / (1024*1024):.2f} MB")
            print()
            print("Next steps:")
            print(f"  1. Test the executable: {exe_path} --help")
            print("  2. Distribute with run_ai_editor.bat (Windows) or run_ai_editor.sh (Mac/Linux)")
            print("  3. Include USER_GUIDE.md for user instructions")
        else:
            print("⚠ Warning: Executable not found in expected location")
            print("Check the build logs for errors.")
        
    except Exception as e:
        print()
        print("=" * 60)
        print("Build Failed!")
        print("=" * 60)
        print(f"Error: {e}")
        print()
        print("Common solutions:")
        print("  1. Ensure PyInstaller is installed: pip install pyinstaller")
        print("  2. Install all dependencies: pip install -r requirements.txt")
        print("  3. Run as administrator on Windows")
        print("  4. Check for missing imports in the error log")
        sys.exit(1)

if __name__ == '__main__':
    build_executable()
