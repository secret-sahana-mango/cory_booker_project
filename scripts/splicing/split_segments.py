#split audio segments according to their timestamp, add them into segments folder

import os
import pandas as pd
from datetime import timedelta
from moviepy.video.io.ffmpeg_tools import ffmpeg_extract_subclip
from moviepy import AudioFileClip

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs", "segments")

def convert_to_seconds(time_str):
    h, m, s, us = map(int, time_str.split(':'))
    return h*3600 + m*60 + s + (us / 1_000_000)
def split_audio(csv_path, wav_path):
    df = pd.read_csv(csv_path)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for _, row in df.iterrows():
        marker_name = str(row["Marker Name"]).strip()
        in_time = convert_to_seconds(row["In"])
        out_time = convert_to_seconds(row["Out"])

        segment_dir = os.path.join(OUTPUT_DIR, marker_name)
        os.makedirs(segment_dir, exist_ok=True)

        out_file = os.path.join(segment_dir, f"{marker_name}.wav")

        # Fast + accurate ffmpeg slicing (correct order of arguments)
        cmd = (
            f'ffmpeg -y -ss {in_time} -to {out_time} '
            f'-i "{wav_path}" -acodec pcm_s16le "{out_file}"'
        )
        os.system(cmd)

        print(f"Saved: {out_file}")

def split_laudio(csv_path, wav_path):
    df = pd.read_csv(csv_path)
    audio = AudioFileClip(wav_path)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for _, row in df.iterrows():
        marker_name = str(row["Marker Name"]).strip()
        in_time = convert_to_seconds(row["In"])
        out_time = convert_to_seconds(row["Out"])

        segment_dir = os.path.join(OUTPUT_DIR, marker_name)
        os.makedirs(segment_dir, exist_ok=True)

        out_file = os.path.join(segment_dir, f"{marker_name}.wav")

        clip = audio.subclipped(in_time, out_time)
        clip.write_audiofile(out_file, codec="pcm_s16le")
        clip.close()

        print(f"Saved: {out_file}")

    audio.close()
    print("Done splitting all segments.")


def main():
    #m4a_path = os.path.join(DATA_DIR, "extracted_audio.m4a")
    wav_path = os.path.join(DATA_DIR, "extracted_audio.wav")
    #if not os.path.exists(wav_path):
        #print("Converting M4A to WAV...")
        #audio = AudioFileClip(m4a_path)
        #audio.write_audiofile(wav_path, codec="pcm_s16le")
        #audio.close()
    csv_path = os.path.join(DATA_DIR, "timestamps.csv")

    split_audio(csv_path, wav_path)


if __name__ == "__main__":
    main()