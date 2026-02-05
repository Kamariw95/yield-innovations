#!/usr/bin/env python3
"""
YouTube to MP3 downloader for Yield Innovations product videos.

Usage:
    python3 yt_download.py
    python3 yt_download.py --channel https://www.youtube.com/@YieldInnovations

Requirements:
    pip3 install yt-dlp
    brew install ffmpeg
"""

import argparse
import sys
from pathlib import Path

try:
    import yt_dlp
except ImportError:
    print("yt-dlp not installed. Run: pip3 install yt-dlp")
    sys.exit(1)


SCRIPT_DIR = Path(__file__).parent.parent
OUTPUT_DIR = SCRIPT_DIR / "data" / "audio"


def download(url: str, output_dir: Path) -> None:
    """Download video(s) as MP3."""
    output_dir.mkdir(parents=True, exist_ok=True)

    opts = {
        'format': 'bestaudio[ext=m4a]/bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'outtmpl': str(output_dir / '%(title)s.%(ext)s'),
        'ignoreerrors': True,
        'quiet': False,
        'retries': 3,
        'extractor_args': {
            'youtube': {
                'player_client': ['android', 'web'],  # Android client avoids 403s
            }
        },
    }

    with yt_dlp.YoutubeDL(opts) as ydl:
        print(f"\nDownloading from: {url}")
        print(f"Saving to: {output_dir}\n")
        ydl.download([url])


def main():
    parser = argparse.ArgumentParser(description='Download YouTube as MP3')
    parser.add_argument('url', nargs='?', help='Video, playlist, or channel URL')
    parser.add_argument('--channel', '-c', help='Channel URL')
    parser.add_argument('--output', '-o', default=str(OUTPUT_DIR))

    args = parser.parse_args()

    url = args.channel or args.url or 'https://www.youtube.com/@YieldInnovations/videos'
    if not args.channel and not args.url:
        print("No URL provided, defaulting to Yield Innovations channel")

    download(url, Path(args.output))
    print(f"\nDone! Files in: {args.output}")


if __name__ == '__main__':
    main()
