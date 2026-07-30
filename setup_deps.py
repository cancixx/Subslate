import os
import zipfile
import urllib.request
from pathlib import Path

def download_ffmpeg():
    ffmpeg_exe = Path("ffmpeg.exe")
    ffprobe_exe = Path("ffprobe.exe")

    if ffmpeg_exe.exists() and ffprobe_exe.exists():
        print("[+] FFmpeg and FFprobe are already installed.")
        return

    print("[*] FFmpeg and FFprobe missing! Downloading automatically...")
    zip_path = Path("ffmpeg_temp.zip")

    try:
        url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response, open(zip_path, 'wb') as out_file:
            out_file.write(response.read())

        print("[*] Extracting archive...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            for file_info in zip_ref.infolist():
                if file_info.filename.endswith("ffmpeg.exe"):
                    file_info.filename = "ffmpeg.exe"
                    zip_ref.extract(file_info, ".")
                elif file_info.filename.endswith("ffprobe.exe"):
                    file_info.filename = "ffprobe.exe"
                    zip_ref.extract(file_info, ".")

        if zip_path.exists():
            os.remove(zip_path)
        print("[+] FFmpeg setup complete!")
    except Exception as e:
        print(f"[-] FFmpeg download failed: {e}")

if __name__ == "__main__":
    download_ffmpeg()