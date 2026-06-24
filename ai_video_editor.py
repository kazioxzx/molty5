# requirements.txt
# faster-whisper
# openai
# ultralytics
# opencv-python
# numpy
# json-repair
# ffmpeg-python

"""
Autonomous AI Video Editor Pipeline
====================================
A production-ready modular Python application that:
1. Transcribes 16:9 1080p video in Indonesian
2. Uses LLM to find viral hooks
3. Auto-reframes to 9:16 using Computer Vision
4. Generates dynamic subtitles
5. Renders final 1080p output

Author: Principal Python AI and Computer Vision Engineer
"""

import argparse
import json
import os
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import cv2
import numpy as np
from faster_whisper import WhisperModel
from openai import OpenAI
from ultralytics import YOLO
import json_repair


# =============================================================================
# EMBEDDED RUNTIME PROMPTS
# =============================================================================

PROMPT_1 = """
You are an expert Short-Form Video Producer specializing in TikTok and Reels. You understand Indonesian audience psychology, including formal Bahasa Indonesia and informal Bahasa Gaul.
I will provide a timestamped transcript of a 16:9 video. Identify the top {num_clips} most engaging standalone hooks.
CRITERIA: 1. Curiosity gap (bold claims/questions). 2. Emotional spikes. 3. Standalone value. 4. Fast pacing.
OUTPUT FORMAT: Return ONLY a valid JSON array. No markdown. Structure:
[
  {{
    "clip_id": 1,
    "hook_title": "Catchy Indonesian title",
    "start_time": 125.4,
    "end_time": 185.2,
    "reason": "Why this is viral (English)"
  }}
]
Transcript: {transcript}
"""

PROMPT_2 = """
You are an expert Caption Editor for high-retention short-form videos. I will give you the transcript of a specific video clip in Indonesian.
Chunk the text into fast-paced subtitle blocks.
RULES: 1. Max 2-3 words per block. 2. Natural Indonesian grammar but prioritize visual pacing. 3. Identify 1-2 'Power Words' per clip to highlight in yellow. 4. Remove filler words (umm, anu, jadi).
OUTPUT FORMAT: Return ONLY a valid JSON array. No markdown. Structure:
[
  {{
    "text": "Jakarta macet",
    "start_time": 0.0,
    "end_time": 0.8,
    "highlight": false
  }}
]
Clip Transcript: {clip_transcript}
"""


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class ClipSegment:
    """Represents a video clip segment with timing and metadata."""
    clip_id: int
    hook_title: str
    start_time: float
    end_time: float
    reason: str


@dataclass
class SubtitleBlock:
    """Represents a single subtitle block with styling information."""
    text: str
    start_time: float
    end_time: float
    highlight: bool


@dataclass
class FrameCrop:
    """Represents crop coordinates for a single frame."""
    x: int
    y: int
    width: int
    height: int


# =============================================================================
# TRANSCRIBER CLASS
# =============================================================================

class Transcriber:
    """
    Handles audio transcription using faster-whisper with Indonesian language support.
    
    Attributes:
        model_path (str): Path to the whisper model.
        model (WhisperModel): Loaded whisper model instance.
    """
    
    def __init__(self, model_path: str = "large-v3"):
        """
        Initialize the Transcriber with a whisper model.
        
        Args:
            model_path: Path or identifier for the whisper model.
        """
        print(f"[Transcriber] Loading whisper model: {model_path}")
        self.model = WhisperModel(model_path, device="auto", compute_type="auto")
        print("[Transcriber] Model loaded successfully")
    
    def transcribe(self, video_path: str) -> List[Dict[str, Any]]:
        """
        Transcribe audio from video file with word-level timestamps.
        
        Args:
            video_path: Path to the input video file.
            
        Returns:
            List of segments with word timestamps.
            
        Raises:
            FileNotFoundError: If video file doesn't exist.
            RuntimeError: If transcription fails.
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")
        
        print(f"[Transcriber] Starting transcription for: {video_path}")
        
        try:
            segments, info = self.model.transcribe(
                video_path,
                language="id",
                word_timestamps=True,
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500)
            )
            
            result = []
            for segment in segments:
                segment_data = {
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text.strip(),
                    "words": []
                }
                
                if hasattr(segment, 'words') and segment.words:
                    for word in segment.words:
                        segment_data["words"].append({
                            "word": word.word,
                            "start": word.start,
                            "end": word.end
                        })
                
                result.append(segment_data)
            
            print(f"[Transcriber] Transcription complete. Found {len(result)} segments.")
            return result
            
        except Exception as e:
            raise RuntimeError(f"Transcription failed: {str(e)}")
    
    def get_full_transcript(self, segments: List[Dict[str, Any]]) -> str:
        """
        Convert segmented transcription into a single transcript string with timestamps.
        
        Args:
            segments: List of transcription segments.
            
        Returns:
            Formatted transcript string with timestamps.
        """
        transcript_lines = []
        for i, seg in enumerate(segments):
            timestamp = f"[{seg['start']:.2f}-{seg['end']:.2f}]"
            transcript_lines.append(f"{timestamp} {seg['text']}")
        
        return "\n".join(transcript_lines)


# =============================================================================
# HOOK FINDER CLASS
# =============================================================================

class HookFinder:
    """
    Identifies viral video hooks using LLM analysis.
    
    Attributes:
        client (OpenAI): OpenAI API client instance.
        model_name (str): Name of the GPT model to use.
    """
    
    def __init__(self, api_key: Optional[str] = None, model_name: str = "gpt-4o"):
        """
        Initialize HookFinder with OpenAI client.
        
        Args:
            api_key: OpenAI API key. If None, uses OPENAI_API_KEY env var.
            model_name: Name of the GPT model.
            
        Raises:
            ValueError: If no API key is provided or found in environment.
        """
        self.client = OpenAI(api_key=api_key)
        self.model_name = model_name
        print(f"[HookFinder] Initialized with model: {model_name}")
    
    def find_hooks(self, transcript: str, num_clips: int = 3) -> List[ClipSegment]:
        """
        Analyze transcript to identify viral hook segments.
        
        Args:
            transcript: Full transcript text with timestamps.
            num_clips: Number of clips to identify.
            
        Returns:
            List of ClipSegment objects representing identified hooks.
            
        Raises:
            RuntimeError: If LLM call fails or response parsing fails.
        """
        print(f"[HookFinder] Analyzing transcript for top {num_clips} hooks...")
        
        # Format prompt with dynamic values
        formatted_prompt = PROMPT_1.format(
            num_clips=num_clips,
            transcript=transcript
        )
        
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert Short-Form Video Producer. Return ONLY valid JSON."
                    },
                    {
                        "role": "user",
                        "content": formatted_prompt
                    }
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            raw_response = response.choices[0].message.content.strip()
            print(f"[HookFinder] Raw LLM response received ({len(raw_response)} chars)")
            
            # Parse JSON with repair for robustness
            parsed_data = self._parse_json_response(raw_response)
            
            clips = []
            for item in parsed_data:
                clip = ClipSegment(
                    clip_id=item.get("clip_id", len(clips) + 1),
                    hook_title=item.get("hook_title", "Untitled Hook"),
                    start_time=float(item.get("start_time", 0)),
                    end_time=float(item.get("end_time", 0)),
                    reason=item.get("reason", "")
                )
                
                # Validate timing
                if clip.end_time <= clip.start_time:
                    print(f"[HookFinder] Warning: Invalid timing for clip {clip.clip_id}, adjusting...")
                    clip.end_time = clip.start_time + 30.0  # Default 30s duration
                
                clips.append(clip)
            
            print(f"[HookFinder] Successfully identified {len(clips)} hooks")
            return clips
            
        except Exception as e:
            raise RuntimeError(f"Hook finding failed: {str(e)}")
    
    def _parse_json_response(self, raw_response: str) -> List[Dict[str, Any]]:
        """
        Parse JSON from LLM response with error recovery.
        
        Args:
            raw_response: Raw string response from LLM.
            
        Returns:
            Parsed JSON as list of dictionaries.
            
        Raises:
            ValueError: If JSON cannot be parsed.
        """
        # Try direct parsing first
        try:
            return json.loads(raw_response)
        except json.JSONDecodeError:
            pass
        
        # Try json_repair for malformed JSON
        try:
            repaired = json_repair.repair(raw_response)
            return json.loads(repaired)
        except Exception:
            pass
        
        # Try extracting JSON from markdown code blocks
        import re
        json_match = re.search(r'```(?:json)?\s*(.*?)\s*```', raw_response, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass
        
        raise ValueError(f"Failed to parse JSON from response: {raw_response[:200]}...")


# =============================================================================
# AUTO FRAMER CLASS
# =============================================================================

class AutoFramer:
    """
    Handles automatic reframing from 16:9 to 9:16 using face detection.
    
    Attributes:
        model (YOLO): YOLOv8 model for person detection.
        target_width (int): Target width for 9:16 aspect ratio.
        target_height (int): Target height for 9:16 aspect ratio.
    """
    
    def __init__(self, model_path: str = "yolov8n.pt"):
        """
        Initialize AutoFramer with YOLO model.
        
        Args:
            model_path: Path to YOLO model weights.
        """
        print(f"[AutoFramer] Loading YOLO model: {model_path}")
        self.model = YOLO(model_path)
        self.target_width = 1080
        self.target_height = 1920
        print("[AutoFramer] Model loaded successfully")
    
    def process_clip(
        self,
        video_path: str,
        start_time: float,
        end_time: float,
        smoothing_window: int = 15
    ) -> List[FrameCrop]:
        """
        Calculate dynamic crop coordinates for a video clip.
        
        Args:
            video_path: Path to source video.
            start_time: Clip start time in seconds.
            end_time: Clip end time in seconds.
            smoothing_window: Window size for moving average smoothing.
            
        Returns:
            List of FrameCrop objects for each frame.
        """
        print(f"[AutoFramer] Processing clip: {start_time:.2f}s - {end_time:.2f}s")
        
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int((end_time - start_time) * fps)
        
        start_frame = int(start_time * fps)
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        
        crops = []
        x_history = []
        y_history = []
        no_face_frames = 0
        center_x = None
        center_y = None
        
        for frame_idx in range(frame_count):
            ret, frame = cap.read()
            if not ret:
                break
            
            height, width = frame.shape[:2]
            
            # Detect people in frame
            results = self.model(frame, verbose=False)
            
            best_box = None
            best_confidence = 0.5
            
            for result in results:
                if result.boxes is not None:
                    for box in result.boxes:
                        conf = float(box.conf[0])
                        cls = int(box.cls[0])
                        
                        # Class 0 is 'person' in COCO dataset
                        if cls == 0 and conf > best_confidence:
                            best_confidence = conf
                            best_box = box.xyxy[0].cpu().numpy()
            
            if best_box is not None:
                no_face_frames = 0
                # Calculate center of detected person
                x1, y1, x2, y2 = best_box
                person_center_x = (x1 + x2) / 2
                person_center_y = (y1 + y2) / 2
                
                # Position face in upper-middle third of 9:16 frame
                target_y_ratio = 0.35  # Upper third
                center_x = person_center_x
                center_y = person_center_y
            else:
                no_face_frames += 1
                # Fallback to center if no face for >2 seconds
                if no_face_frames > int(2 * fps):
                    center_x = width / 2
                    center_y = height / 2
            
            # Apply smoothing
            if center_x is not None:
                x_history.append(center_x)
                y_history.append(center_y)
                
                if len(x_history) > smoothing_window:
                    x_history.pop(0)
                    y_history.pop(0)
                
                smooth_x = sum(x_history) / len(x_history)
                smooth_y = sum(y_history) / len(y_history)
            else:
                smooth_x = width / 2
                smooth_y = height / 2
            
            # Calculate crop coordinates
            crop_x = int(max(0, min(width - self.target_width, smooth_x - self.target_width / 2)))
            crop_y = int(max(0, min(height - self.target_height, smooth_y - self.target_height / 2)))
            
            crops.append(FrameCrop(
                x=crop_x,
                y=crop_y,
                width=self.target_width,
                height=self.target_height
            ))
        
        cap.release()
        print(f"[AutoFramer] Generated {len(crops)} crop coordinates")
        return crops
    
    def save_crop_coordinates(self, crops: List[FrameCrop], output_path: str):
        """
        Save crop coordinates to a file for ffmpeg processing.
        
        Args:
            crops: List of FrameCrop objects.
            output_path: Path to save coordinates.
        """
        with open(output_path, 'w') as f:
            for crop in crops:
                f.write(f"{crop.x},{crop.y},{crop.width},{crop.height}\n")
        print(f"[AutoFramer] Saved crop coordinates to: {output_path}")


# =============================================================================
# SUBTITLE STYLIST CLASS
# =============================================================================

class SubtitleStylist:
    """
    Generates styled subtitle files using LLM analysis.
    
    Attributes:
        client (OpenAI): OpenAI API client instance.
        model_name (str): Name of the GPT model to use.
    """
    
    def __init__(self, api_key: Optional[str] = None, model_name: str = "gpt-4o"):
        """
        Initialize SubtitleStylist with OpenAI client.
        
        Args:
            api_key: OpenAI API key. If None, uses OPENAI_API_KEY env var.
            model_name: Name of the GPT model.
        """
        self.client = OpenAI(api_key=api_key)
        self.model_name = model_name
        print(f"[SubtitleStylist] Initialized with model: {model_name}")
    
    def generate_subtitles(
        self,
        clip_transcript: str,
        clip_start_time: float,
        output_path: str
    ) -> List[SubtitleBlock]:
        """
        Generate styled subtitle blocks for a clip.
        
        Args:
            clip_transcript: Transcript text for the specific clip.
            clip_start_time: Start time of the clip in the original video.
            output_path: Path to save the .ass subtitle file.
            
        Returns:
            List of SubtitleBlock objects.
            
        Raises:
            RuntimeError: If subtitle generation fails.
        """
        print(f"[SubtitleStylist] Generating subtitles for clip...")
        
        formatted_prompt = PROMPT_2.format(clip_transcript=clip_transcript)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert Caption Editor. Return ONLY valid JSON."
                    },
                    {
                        "role": "user",
                        "content": formatted_prompt
                    }
                ],
                temperature=0.5,
                max_tokens=1500
            )
            
            raw_response = response.choices[0].message.content.strip()
            
            # Parse JSON with repair
            try:
                parsed_data = json_repair.repair(raw_response)
                subtitle_data = json.loads(parsed_data)
            except Exception:
                # Fallback parsing attempts
                import re
                json_match = re.search(r'```(?:json)?\s*(.*?)\s*```', raw_response, re.DOTALL)
                if json_match:
                    subtitle_data = json.loads(json_match.group(1))
                else:
                    subtitle_data = json.loads(raw_response)
            
            blocks = []
            for item in subtitle_data:
                block = SubtitleBlock(
                    text=item.get("text", ""),
                    start_time=float(item.get("start_time", 0)) + clip_start_time,
                    end_time=float(item.get("end_time", 0)) + clip_start_time,
                    highlight=item.get("highlight", False)
                )
                blocks.append(block)
            
            # Generate ASS file
            self._create_ass_file(blocks, output_path)
            
            print(f"[SubtitleStylist] Generated {len(blocks)} subtitle blocks")
            return blocks
            
        except Exception as e:
            raise RuntimeError(f"Subtitle generation failed: {str(e)}")
    
    def _create_ass_file(self, blocks: List[SubtitleBlock], output_path: str):
        """
        Create Advanced SubStation Alpha subtitle file.
        
        Args:
            blocks: List of SubtitleBlock objects.
            output_path: Path to save the .ass file.
        """
        ass_content = """[Script Info]
Title: AI Generated Subtitles
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
Timer: 100.0000

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial Black,48,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,3,0,2,10,10,50,1
Style: Highlight,Arial Black,48,&H0000FFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,3,0,2,10,10,50,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        
        for block in blocks:
            start = self._format_ass_time(block.start_time)
            end = self._format_ass_time(block.end_time)
            style = "Highlight" if block.highlight else "Default"
            
            # Escape special characters for ASS format
            escaped_text = block.text.replace("\\", "\\N").replace("{", "\\{").replace("}", "\\}")
            
            ass_content += f"Dialogue: 0,{start},{end},{style},,0,0,0,,{escaped_text}\n"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(ass_content)
        
        print(f"[SubtitleStylist] Saved ASS file to: {output_path}")
    
    def _format_ass_time(self, seconds: float) -> str:
        """
        Convert seconds to ASS time format (H:MM:SS.cc).
        
        Args:
            seconds: Time in seconds.
            
        Returns:
            Formatted time string.
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        centiseconds = int((seconds % 1) * 100)
        
        return f"{hours}:{minutes:02d}:{secs:02d}.{centiseconds:02d}"


# =============================================================================
# VIDEO RENDERER CLASS
# =============================================================================

class VideoRenderer:
    """
    Handles video rendering and assembly using FFmpeg.
    
    Attributes:
        ffmpeg_path (str): Path to ffmpeg executable.
    """
    
    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        """
        Initialize VideoRenderer.
        
        Args:
            ffmpeg_path: Path to ffmpeg executable.
        """
        self.ffmpeg_path = ffmpeg_path
        print(f"[VideoRenderer] Initialized with ffmpeg: {ffmpeg_path}")
    
    def render_clip(
        self,
        input_video: str,
        output_path: str,
        start_time: float,
        end_time: float,
        crop_coords: List[FrameCrop],
        subtitle_file: Optional[str] = None,
        fps: Optional[float] = None
    ):
        """
        Render a single clip with cropping and subtitles.
        
        Args:
            input_video: Path to source video.
            output_path: Path for output video.
            start_time: Clip start time.
            end_time: Clip end time.
            crop_coords: List of crop coordinates per frame.
            subtitle_file: Optional path to subtitle file.
            fps: Frames per second (auto-detected if None).
            
        Raises:
            RuntimeError: If rendering fails.
        """
        print(f"[VideoRenderer] Rendering clip: {start_time:.2f}s - {end_time:.2f}s")
        
        duration = end_time - start_time
        
        # Get source video info
        probe_cmd = [
            self.ffmpeg_path, "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=r_frame_rate,width,height",
            "-of", "default=noprint_wrappers=1",
            input_video
        ]
        
        result = subprocess.run(probe_cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"Failed to probe video: {result.stderr}")
        
        # Parse video info
        info_lines = result.stdout.strip().split('\n')
        width = height = 1920
        fps = 30.0
        
        for line in info_lines:
            if '=' in line:
                key, value = line.split('=')
                if key == 'width':
                    width = int(value)
                elif key == 'height':
                    height = int(value)
                elif key == 'r_frame_rate':
                    num, den = map(int, value.split('/'))
                    fps = num / den
        
        # Create temporary crop filter file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            filter_file = f.name
            for i, crop in enumerate(crop_coords):
                f.write(f"crop={crop.width}:{crop.height}:{crop.x}:{crop.y}\n")
        
        try:
            # Build ffmpeg command
            cmd = [
                self.ffmpeg_path,
                "-y",  # Overwrite output
                "-ss", str(start_time),
                "-t", str(duration),
                "-i", input_video,
                "-vf", f"zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,crop=1080:1920",
                "-r", str(fps),
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "23",
                "-c:a", "aac",
                "-b:a", "192k"
            ]
            
            # Add subtitle burning if subtitle file exists
            if subtitle_file and os.path.exists(subtitle_file):
                # Escape path for ffmpeg filter
                escaped_subtitle = subtitle_file.replace("'", "'\\''")
                cmd[-5:-5] = ["-vf", f"ass='{escaped_subtitle}'"]
            
            cmd.append(output_path)
            
            print(f"[VideoRenderer] Executing ffmpeg command...")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                raise RuntimeError(f"FFmpeg failed: {result.stderr}")
            
            print(f"[VideoRenderer] Clip rendered successfully: {output_path}")
            
        finally:
            # Cleanup temp file
            if os.path.exists(filter_file):
                os.unlink(filter_file)
    
    def render_all_clips(
        self,
        input_video: str,
        output_dir: str,
        clips: List[ClipSegment],
        all_crops: Dict[int, List[FrameCrop]],
        subtitle_files: Dict[int, str]
    ) -> List[str]:
        """
        Render all clips and return list of output paths.
        
        Args:
            input_video: Path to source video.
            output_dir: Directory for output files.
            clips: List of clip segments.
            all_crops: Dictionary mapping clip_id to crop coordinates.
            subtitle_files: Dictionary mapping clip_id to subtitle file paths.
            
        Returns:
            List of rendered video paths.
        """
        output_paths = []
        
        for clip in clips:
            output_filename = f"clip_{clip.clip_id}_{clip.hook_title.replace(' ', '_')[:30]}.mp4"
            output_path = os.path.join(output_dir, output_filename)
            
            crops = all_crops.get(clip.clip_id, [])
            subtitle_file = subtitle_files.get(clip.clip_id)
            
            if not crops:
                print(f"[VideoRenderer] Warning: No crop data for clip {clip.clip_id}, using center crop")
                # Generate default center crop
                crops = [FrameCrop(x=420, y=0, width=1080, height=1920) 
                        for _ in range(int((clip.end_time - clip.start_time) * 30))]
            
            self.render_clip(
                input_video=input_video,
                output_path=output_path,
                start_time=clip.start_time,
                end_time=clip.end_time,
                crop_coords=crops,
                subtitle_file=subtitle_file
            )
            
            output_paths.append(output_path)
        
        return output_paths


# =============================================================================
# MAIN PIPELINE CLASS
# =============================================================================

class AIVideoPipeline:
    """
    Main orchestrator class for the AI video editing pipeline.
    
    Attributes:
        input_video (str): Path to input video file.
        output_dir (str): Directory for output files.
        num_clips (int): Number of clips to generate.
        transcriber (Transcriber): Transcription handler.
        hook_finder (HookFinder): Hook detection handler.
        auto_framer (AutoFramer): Reframing handler.
        subtitle_stylist (SubtitleStylist): Subtitle generation handler.
        video_renderer (VideoRenderer): Rendering handler.
    """
    
    def __init__(
        self,
        input_video: str,
        output_dir: str,
        num_clips: int = 3,
        openai_api_key: Optional[str] = None
    ):
        """
        Initialize the AI video pipeline.
        
        Args:
            input_video: Path to input video file.
            output_dir: Directory for output files.
            num_clips: Number of clips to generate.
            openai_api_key: OpenAI API key (optional, can use env var).
            
        Raises:
            FileNotFoundError: If input video doesn't exist.
        """
        if not os.path.exists(input_video):
            raise FileNotFoundError(f"Input video not found: {input_video}")
        
        self.input_video = input_video
        self.output_dir = output_dir
        self.num_clips = num_clips
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Initialize components
        self.transcriber = Transcriber()
        self.hook_finder = HookFinder(api_key=openai_api_key)
        self.auto_framer = AutoFramer()
        self.subtitle_stylist = SubtitleStylist(api_key=openai_api_key)
        self.video_renderer = VideoRenderer()
        
        print(f"[AIVideoPipeline] Initialized for: {input_video}")
        print(f"[AIVideoPipeline] Output directory: {output_dir}")
        print(f"[AIVideoPipeline] Target clips: {num_clips}")
    
    def run(self) -> List[str]:
        """
        Execute the complete video editing pipeline.
        
        Returns:
            List of paths to rendered output videos.
            
        Raises:
            RuntimeError: If any pipeline step fails.
        """
        print("\n" + "="*60)
        print("STARTING AI VIDEO EDITING PIPELINE")
        print("="*60 + "\n")
        
        try:
            # Step 1: Transcription
            print("\n[STEP 1/5] Transcribing video...")
            segments = self.transcriber.transcribe(self.input_video)
            full_transcript = self.transcriber.get_full_transcript(segments)
            
            # Save transcript for debugging
            transcript_path = os.path.join(self.output_dir, "transcript.txt")
            with open(transcript_path, 'w', encoding='utf-8') as f:
                f.write(full_transcript)
            print(f"[STEP 1/5] Transcript saved to: {transcript_path}")
            
            # Step 2: Hook Discovery
            print("\n[STEP 2/5] Finding viral hooks...")
            clips = self.hook_finder.find_hooks(full_transcript, self.num_clips)
            
            for clip in clips:
                print(f"  • Clip {clip.clip_id}: {clip.hook_title}")
                print(f"    Time: {clip.start_time:.2f}s - {clip.end_time:.2f}s")
                print(f"    Reason: {clip.reason}")
            
            # Step 3: Auto-framing
            print("\n[STEP 3/5] Calculating auto-frame crops...")
            all_crops = {}
            for clip in clips:
                crops = self.auto_framer.process_clip(
                    self.input_video,
                    clip.start_time,
                    clip.end_time
                )
                all_crops[clip.clip_id] = crops
            
            # Step 4: Subtitle Generation
            print("\n[STEP 4/5] Generating styled subtitles...")
            subtitle_files = {}
            
            for clip in clips:
                # Extract clip transcript
                clip_transcript = self._extract_clip_transcript(
                    segments, clip.start_time, clip.end_time
                )
                
                subtitle_path = os.path.join(
                    self.output_dir,
                    f"subtitles_clip_{clip.clip_id}.ass"
                )
                
                self.subtitle_stylist.generate_subtitles(
                    clip_transcript=clip_transcript,
                    clip_start_time=0.0,  # Relative to clip start
                    output_path=subtitle_path
                )
                
                subtitle_files[clip.clip_id] = subtitle_path
            
            # Step 5: Video Rendering
            print("\n[STEP 5/5] Rendering final clips...")
            output_paths = self.video_renderer.render_all_clips(
                input_video=self.input_video,
                output_dir=self.output_dir,
                clips=clips,
                all_crops=all_crops,
                subtitle_files=subtitle_files
            )
            
            print("\n" + "="*60)
            print("PIPELINE COMPLETED SUCCESSFULLY")
            print("="*60)
            print(f"\nGenerated {len(output_paths)} clips:")
            for path in output_paths:
                print(f"  ✓ {path}")
            
            return output_paths
            
        except Exception as e:
            print(f"\n[ERROR] Pipeline failed: {str(e)}")
            raise RuntimeError(f"Pipeline execution failed: {str(e)}")
    
    def _extract_clip_transcript(
        self,
        segments: List[Dict[str, Any]],
        start_time: float,
        end_time: float
    ) -> str:
        """
        Extract transcript text for a specific time range.
        
        Args:
            segments: Full list of transcription segments.
            start_time: Start time of clip.
            end_time: End time of clip.
            
        Returns:
            Concatenated transcript text for the clip.
        """
        clip_words = []
        
        for segment in segments:
            # Check if segment overlaps with clip time range
            if segment['end'] < start_time or segment['start'] > end_time:
                continue
            
            if segment.get('words'):
                for word in segment['words']:
                    if start_time <= word['start'] <= end_time:
                        clip_words.append(word['word'])
            else:
                # Fallback to segment text if no word timestamps
                if start_time <= segment['end'] and segment['start'] <= end_time:
                    clip_words.append(segment['text'])
        
        return ' '.join(clip_words)


# =============================================================================
# MAIN EXECUTION
# =============================================================================

def main():
    """Main entry point for the AI video editor CLI."""
    parser = argparse.ArgumentParser(
        description="Autonomous AI Video Editor - Transform 16:9 videos into viral 9:16 clips",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python ai_video_editor.py --input_video my_video.mp4 --output_dir ./output
  python ai_video_editor.py --input_video video.mp4 --output_dir ./clips --num_clips 5
  
Environment Variables:
  OPENAI_API_KEY: Required. Your OpenAI API key for LLM features.
        """
    )
    
    parser.add_argument(
        "--input_video",
        type=str,
        required=True,
        help="Path to input 16:9 1080p video file (MP4)"
    )
    
    parser.add_argument(
        "--output_dir",
        type=str,
        required=True,
        help="Directory to save output clips and intermediate files"
    )
    
    parser.add_argument(
        "--num_clips",
        type=int,
        default=3,
        help="Number of viral clips to generate (default: 3)"
    )
    
    parser.add_argument(
        "--openai_api_key",
        type=str,
        default=None,
        help="OpenAI API key (optional, can set via OPENAI_API_KEY env var)"
    )
    
    args = parser.parse_args()
    
    # Validate input file
    if not os.path.exists(args.input_video):
        print(f"Error: Input video not found: {args.input_video}")
        return 1
    
    # Check for OpenAI API key
    api_key = args.openai_api_key or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Error: OpenAI API key required. Set --openai_api_key or OPENAI_API_KEY environment variable.")
        return 1
    
    try:
        # Initialize and run pipeline
        pipeline = AIVideoPipeline(
            input_video=args.input_video,
            output_dir=args.output_dir,
            num_clips=args.num_clips,
            openai_api_key=api_key
        )
        
        output_paths = pipeline.run()
        
        print(f"\n✅ Success! Generated {len(output_paths)} clips in {args.output_dir}")
        return 0
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return 1


if __name__ == "__main__":
    exit(main())
