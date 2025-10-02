# YouTube Subtitle Downloader

A simple GUI application to download subtitles from YouTube videos with translation support.

## Features

- Download manual and auto-generated YouTube captions
- Support for multiple languages (enter language code like en, es, fr)
- Convert subtitles to TXT, SRT, or VTT formats
- Automatic translation to English (for non-English subtitles)
- Option to auto-copy subtitle content to clipboard
- Opens subtitle file automatically after download

## Installation

### Windows (Recommended)
1. Clone the repository
2. Run `YT_Sub_Downloader.bat` - this installs dependencies and launches the app

### Other Systems
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Run: `python main.py`

## Usage

1. Enter a YouTube URL
2. Enter language code (default: en)
3. Select format (txt, srt, or vtt)
4. Check "Auto-copy subtitle content to clipboard" if desired
5. Click "Download Subtitles"

## Requirements

- Python 3.6+
- yt-dlp
- googletrans==4.0.0-rc1
- pyperclip

## Notes

- Supports both manual subtitles and auto-generated captions
- Videos must be publicly accessible
- Subtitle files open automatically after download
- TXT format removes timestamps, SRT/VTT preserve them
