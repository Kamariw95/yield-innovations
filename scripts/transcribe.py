#!/usr/bin/env python3
"""
Transcribe MP3 files using local Whisper model.

Usage:
    python3 transcribe.py                    # Transcribe all MP3s in data/audio
    python3 transcribe.py path/to/file.mp3   # Transcribe single file
    python3 transcribe.py --model large-v3   # Use specific model

Models (speed vs accuracy tradeoff):
    tiny    - Fastest, least accurate (~1GB VRAM)
    base    - Fast, decent accuracy
    small   - Good balance
    medium  - Better accuracy
    large-v3 - Best accuracy, slowest (~10GB VRAM)

Requirements:
    pip3 install faster-whisper
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from faster_whisper import WhisperModel
except ImportError:
    print("faster-whisper not installed. Run: pip3 install faster-whisper")
    sys.exit(1)


SCRIPT_DIR = Path(__file__).parent.parent
AUDIO_DIR = SCRIPT_DIR / "data" / "audio"
OUTPUT_DIR = SCRIPT_DIR / "data" / "transcripts"


def transcribe_file(model: WhisperModel, audio_path: Path, output_dir: Path) -> dict:
    """Transcribe a single audio file and save results."""
    print(f"\nTranscribing: {audio_path.name}")

    segments, info = model.transcribe(
        str(audio_path),
        beam_size=5,
        language="en",
        vad_filter=True,  # Filter out silence
    )

    # Collect all segments
    transcript_segments = []
    full_text = []

    for segment in segments:
        transcript_segments.append({
            "start": round(segment.start, 2),
            "end": round(segment.end, 2),
            "text": segment.text.strip()
        })
        full_text.append(segment.text.strip())

    result = {
        "source_file": audio_path.name,
        "duration_seconds": round(info.duration, 2),
        "language": info.language,
        "full_text": " ".join(full_text),
        "segments": transcript_segments
    }

    # Save JSON with segments
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{audio_path.stem}.json"
    with open(json_path, 'w') as f:
        json.dump(result, f, indent=2)

    # Save plain text
    txt_path = output_dir / f"{audio_path.stem}.txt"
    with open(txt_path, 'w') as f:
        f.write(result["full_text"])

    print(f"  Duration: {result['duration_seconds']}s")
    print(f"  Saved: {json_path.name}")

    return result


def main():
    parser = argparse.ArgumentParser(description='Transcribe audio with Whisper')
    parser.add_argument('files', nargs='*', help='Audio files to transcribe')
    parser.add_argument('--model', '-m', default='base',
                        choices=['tiny', 'base', 'small', 'medium', 'large-v3'],
                        help='Whisper model size (default: base)')
    parser.add_argument('--output', '-o', default=str(OUTPUT_DIR))

    args = parser.parse_args()
    output_dir = Path(args.output)

    # Determine files to process
    if args.files:
        audio_files = [Path(f) for f in args.files]
    else:
        audio_files = sorted(AUDIO_DIR.glob("*.mp3"))

    if not audio_files:
        print("No audio files found")
        sys.exit(1)

    print(f"Model: {args.model}")
    print(f"Files to process: {len(audio_files)}")
    print(f"Output directory: {output_dir}")

    # Load model (downloads on first run)
    print(f"\nLoading Whisper model '{args.model}'...")
    model = WhisperModel(args.model, device="cpu", compute_type="int8")

    # Process all files
    results = []
    for audio_path in audio_files:
        if audio_path.exists():
            result = transcribe_file(model, audio_path, output_dir)
            results.append(result)
        else:
            print(f"File not found: {audio_path}")

    # Summary
    print(f"\n{'='*60}")
    print(f"Transcribed {len(results)} files")
    print(f"Output: {output_dir}")
    print('='*60)


if __name__ == '__main__':
    main()
