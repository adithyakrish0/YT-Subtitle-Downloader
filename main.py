import tkinter as tk
from tkinter import ttk, messagebox
import yt_dlp
from googletrans import Translator
import os
import platform
import subprocess
import pyperclip

def download_subs():
    url = url_entry.get()
    lang = lang_entry.get() or "en"
    sub_format = format_var.get()
    auto_copy = auto_copy_var.get()

    if not url:
        messagebox.showerror("Error", "Please enter a YouTube URL!")
        return

    try:
        # First, get video info to check if subtitles are available
        try:
            with yt_dlp.YoutubeDL({
                'quiet': True, 
                'no_warnings': True,
                'nocheckcertificate': True,
                'http_headers': {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
            }) as ydl:
                info = ydl.extract_info(url, download=False)
                video_id = info['id']
                
                if not info.get('subtitles') and not info.get('automatic_captions'):
                    messagebox.showerror("Error", "No subtitles found (auto or manual).")
                    return
        except Exception as e:
            messagebox.showerror("Error", f"Failed to access video: {str(e)}\n\nThis might be due to:\n- Video is private or deleted\n- Regional restrictions\n- Network connectivity issues")
            return

        # Try multiple approaches to download subtitles
        temp_srt = None
        
        # Approach 1: Direct subtitle extraction with proper headers
        try:
            ydl_opts = {
                'writesubtitles': True,
                'writeautomaticsub': True,
                'subtitleslangs': [lang],
                'subtitlesformat': 'srt',
                'skip_download': True,
                'quiet': True,
                'no_warnings': True,
                'nocheckcertificate': True,
                'outtmpl': f'{video_id}.%(ext)s',
                'http_headers': {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                temp_srt = f"{video_id}.{lang}.srt"
                
                if os.path.exists(temp_srt):
                    print(f"Successfully downloaded subtitles with approach 1: {temp_srt}")
                else:
                    # Try without language code in filename
                    temp_srt = f"{video_id}.srt"
                    if not os.path.exists(temp_srt):
                        raise Exception("Subtitle file not created")
        except Exception as e:
            print(f"Approach 1 failed: {str(e)}")
            temp_srt = None
            
        # Approach 2: Try with different output template
        if not temp_srt:
            try:
                ydl_opts = {
                    'writesubtitles': True,
                    'writeautomaticsub': True,
                    'subtitleslangs': [lang],
                    'subtitlesformat': 'srt',
                    'skip_download': True,
                    'quiet': True,
                    'no_warnings': True,
                    'nocheckcertificate': True,
                    'outtmpl': f'{video_id}.srt',
                    'http_headers': {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                    }
                }
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
                    temp_srt = f"{video_id}.srt"
                    
                    if os.path.exists(temp_srt):
                        print(f"Successfully downloaded subtitles with approach 2: {temp_srt}")
                    else:
                        raise Exception("Subtitle file not created")
            except Exception as e:
                print(f"Approach 2 failed: {str(e)}")
                temp_srt = None
                
        # Approach 3: Try with video download but immediate deletion
        if not temp_srt:
            try:
                ydl_opts = {
                    'writesubtitles': True,
                    'writeautomaticsub': True,
                    'subtitleslangs': [lang],
                    'subtitlesformat': 'srt',
                    'quiet': True,
                    'no_warnings': True,
                    'nocheckcertificate': True,
                    'outtmpl': f'{video_id}.srt',
                    'http_headers': {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                    },
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }]
                }
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
                    temp_srt = f"{video_id}.srt"
                    
                    if os.path.exists(temp_srt):
                        print(f"Successfully downloaded subtitles with approach 3: {temp_srt}")
                        # Delete any video files that might have been downloaded
                        for file in os.listdir():
                            if file.startswith(video_id) and file.endswith(('.mp4', '.webm', '.mkv', '.mp3')):
                                os.remove(file)
                    else:
                        raise Exception("Subtitle file not created")
            except Exception as e:
                print(f"Approach 3 failed: {str(e)}")
                temp_srt = None
        
        # Check if we got a subtitle file
        if not temp_srt or not os.path.exists(temp_srt):
            print(f"Subtitle file not found: {temp_srt}")
            messagebox.showerror("Error", "Failed to download subtitles after multiple attempts. The video might be private, restricted, or unavailable in the selected language.")
            return

        # Check if the subtitle file is not empty
        if os.path.getsize(temp_srt) == 0:
            print(f"Subtitle file is empty: {temp_srt}")
            messagebox.showerror("Error", "Subtitle file is empty after download. The video might be private, restricted, or unavailable in the selected language.")
            return

        # Read the subtitle content early for potential clipboard copy
        with open(temp_srt, 'r', encoding='utf-8') as f:
            subs_content = f.read()

        # Translate if needed
        if lang != 'en':
            translator = Translator()
            translated = translator.translate(subs_content, src=lang, dest='en').text
            with open(temp_srt, 'w', encoding='utf-8') as f:
                f.write(translated)
            subs_content = translated  # Update content with translated version

        # Convert format with clean filename
        output_file = convert_subtitle_format(temp_srt, sub_format)
        os.remove(temp_srt)

        # Read the final content for clipboard if needed
        if auto_copy:
            if sub_format == "txt":
                # For TXT format, we already have clean text
                with open(output_file, 'r', encoding='utf-8') as f:
                    final_content = f.read()
            else:
                # For SRT/VTT, use the original content
                final_content = subs_content
            
            try:
                pyperclip.copy(final_content)
                copy_status = " (content copied to clipboard)"
            except Exception as e:
                copy_status = f" (failed to copy to clipboard: {str(e)})"
        else:
            copy_status = ""

        # Open the file
        open_file(output_file)
        messagebox.showinfo("Success", f"Subtitles saved as: {output_file}{copy_status}")
            
    except Exception as e:
        messagebox.showerror("Error", f"Failed: {str(e)}")

def convert_subtitle_format(input_file, target_format):
    """Convert SRT to TXT/VTT and return the output filename."""
    base_name = os.path.splitext(input_file)[0]
    output_file = f"{base_name}.{target_format}"
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    if target_format == "txt":
        # Extract text only (no timestamps)
        with open(output_file, 'w', encoding='utf-8') as f:
            for line in lines:
                if not (line.strip().isdigit() or '-->' in line or line.strip() == ''):
                    f.write(line)
    elif target_format == "vtt":
        # Convert SRT to VTT
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("WEBVTT\n\n")
            for line in lines:
                f.write(line.replace(',', '.'))  # SRT uses commas, VTT uses dots
    else:
        # Keep as SRT (just rename)
        os.rename(input_file, output_file)
    return output_file

def open_file(filepath):
    """Open the file with the default application based on OS."""
    try:
        if platform.system() == 'Windows':
            os.startfile(filepath)
        elif platform.system() == 'Darwin':  # macOS
            subprocess.run(['open', filepath])
        else:  # Linux
            subprocess.run(['xdg-open', filepath])
    except Exception as e:
        print(f"Could not open file automatically: {e}")

def setup_styles():
    style = ttk.Style()
    
    # Configure main styles
    style.configure('TFrame', background='#f0f0f0')
    style.configure('TLabel', background='#f0f0f0', font=('Segoe UI', 10))
    style.configure('TButton', font=('Segoe UI', 10, 'bold'), padding=6)
    style.configure('TEntry', font=('Segoe UI', 10), padding=5)
    style.configure('TCombobox', font=('Segoe UI', 10), padding=5)
    
    # Create a custom button style
    style.configure('Download.TButton', 
                   foreground='black',
                   background='#2196F3',
                   bordercolor='#2196F3',
                   borderwidth=1,
                   focuscolor='none')
    
    style.map('Download.TButton',
              foreground=[('active', 'black'), ('!active', 'black')],
              background=[('active', '#1976D2'), ('!active', '#2196F3')],
              bordercolor=[('active', '#1976D2'), ('!active', '#2196F3')],
              lightcolor=[('active', '#1976D2'), ('!active', '#2196F3')],
              darkcolor=[('active', '#1976D2'), ('!active', '#2196F3')])

root = tk.Tk()
root.title("YouTube Subtitle Downloader")
root.geometry("500x400")
root.resizable(False, False)
root.configure(bg='#f0f0f0')

# Setup styles
setup_styles()

# Main container
main_frame = ttk.Frame(root, padding="20")
main_frame.pack(fill=tk.BOTH, expand=True)

# Header
header = ttk.Label(main_frame, 
                  text="YouTube Subtitle Downloader",
                  font=('Segoe UI', 14, 'bold'))
header.pack(pady=(0, 20))

# URL Input
url_frame = ttk.Frame(main_frame)
url_frame.pack(fill=tk.X, pady=5)
ttk.Label(url_frame, text="YouTube URL:").pack(side=tk.LEFT, padx=(0, 10))
url_entry = ttk.Entry(url_frame, width=40)
url_entry.pack(side=tk.LEFT, expand=True, fill=tk.X)

# Language Input
lang_frame = ttk.Frame(main_frame)
lang_frame.pack(fill=tk.X, pady=5)
ttk.Label(lang_frame, text="Language (e.g., en, es, fr):").pack(side=tk.LEFT, padx=(0, 10))
lang_entry = ttk.Entry(lang_frame, width=10)
lang_entry.pack(side=tk.LEFT)
lang_entry.insert(0, "en")  # Default: English

# Subtype info
subtitle_info = ttk.Label(main_frame, 
                         text="Supports both manual subtitles and auto-generated captions",
                         font=('Segoe UI', 8),
                         foreground='#666')
subtitle_info.pack(pady=(0, 10))

# Subtitle Format Dropdown
format_frame = ttk.Frame(main_frame)
format_frame.pack(fill=tk.X, pady=5)
ttk.Label(format_frame, text="Subtitle Format:").pack(side=tk.LEFT, padx=(0, 10))
format_var = tk.StringVar(value="txt")  # Default: TXT
format_dropdown = ttk.Combobox(format_frame, 
                              textvariable=format_var, 
                              values=["txt", "srt", "vtt"],
                              state="readonly",
                              width=7)
format_dropdown.pack(side=tk.LEFT)

# Auto-copy checkbox
auto_copy_var = tk.BooleanVar(value=False)  # Default: Off
auto_copy_frame = ttk.Frame(main_frame)
auto_copy_frame.pack(fill=tk.X, pady=5)
auto_copy_check = ttk.Checkbutton(auto_copy_frame, 
                                 text="Auto-copy subtitle content to clipboard",
                                 variable=auto_copy_var)
auto_copy_check.pack()

# Download Button
download_btn = ttk.Button(main_frame, 
                         text="Download Subtitles", 
                         command=download_subs,
                         style='Download.TButton')
download_btn.pack(pady=20)

# Footer
footer = ttk.Label(main_frame, 
                  text="Subtitles will open automatically after download",
                  font=('Segoe UI', 8),
                  foreground='#666')
footer.pack(side=tk.BOTTOM, pady=(20, 0))

# Center the window
root.eval('tk::PlaceWindow . center')
root.mainloop()