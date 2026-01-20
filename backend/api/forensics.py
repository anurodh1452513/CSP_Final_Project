import os
import subprocess

# Get the path to the 'bin' folder relative to this script
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN_PATH = os.path.join(BASE_DIR, 'bin')

# Define paths to the local executables
FFMPEG_EXE = os.path.join(BIN_PATH, 'ffmpeg.exe')
EXIFTOOL_EXE = os.path.join(BIN_PATH, 'exiftool.exe')

def get_metadata_local(file_path):
    # Use the local path instead of just "exiftool"
    result = subprocess.run(
        [EXIFTOOL_EXE, '-j', file_path], 
        capture_output=True, 
        text=True
    )
    return result.stdout