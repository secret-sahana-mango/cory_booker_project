#generate split each clip into intervals of 100 seconds
#later can use these 100 second intervals to extract metrics
import os
import wave
import contextlib
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(abspath(__file__)))
SEGMENTS_DIR = os.path.join(BASE_DIR, "outputs", "segments")

WINDOW_LENGTH = 100.0  #s
STEP_SIZE = 50.0       #s, 50% overlap


def get_audio_duration(wav_path): #returns duration of audio files in seconds
    with contextlib.closing(wave.open(wav_path, 'r')) as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        return frames / float(rate)

def generate_timestamps(wav_path, window_length=WINDOW_LENGTH, step_size=STEP_SIZE):
    """Generate a list of start/end times for sliding windows."""
    duration = get_audio_duration(wav_path)
    timestamps = []
    start = 0.0
    while start < duration:
        end = min(start + window_length, duration) #min handles end (the last clip may be a little shorter)
        timestamps.append({"start_sec": round(start, 2), "end_sec": round(end, 2)})
        start += step_size
    return pd.DataFrame(timestamps)

def main():
    for clip_name in os.listdir(SEGMENTS_DIR):
        if "booker" not in clip_name.lower():
            continue

        clip_dir = os.path.join(SEGMENTS_DIR, clip_name)
        wav_file = os.path.join(clip_dir, f"{clip_name}.wav")

        if not os.path.exists(wav_file):
            print(f"Skipping {clip_name}: WAV file not found")
            continue

        timestamps_df = generate_timestamps(wav_file)
        output_csv = os.path.join(clip_dir, f"{clip_name}.csv")
        timestamps_df.to_csv(output_csv, index=False)
        print(f"Timestamps saved for {clip_name} ({len(timestamps_df)} intervals)")

if __name__ == "__main__":
    main()
