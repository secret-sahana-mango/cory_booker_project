# get_f0.py
import os
import numpy as np
import pandas as pd
import parselmouth
from parselmouth.praat import call

#Fundamental frequency: frequency of vibration of the vocal chords, perceived as a speaker's pitch

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname((os.path.abspath(__file__)))))
SEGMENTS_DIR = os.path.join(BASE_DIR, "outputs", "segments")

def extract_f0(audio_path, f0_min=75, f0_max=500, time_step=0.01):
    #Will extract a raw F0 values from an audio file using Parselmouth "praat"
    #Returns a df with time, F0 columns.

    sound = parselmouth.Sound(audio_path)
    pitch = sound.to_pitch()
    times = pitch.xs()
    f0_values = [pitch.get_value_at_time(t) for t in times] #none if unvoiced
    return pd.DataFrame({"time": times, "F0": f0_values})

def compute_f0_stats(df):
    """Compute summary statistics from a raw F0 DataFrame."""
    f0_values = df["F0"].dropna()
    if len(f0_values) == 0: #handle cases where f0 may be undefined
        return {
            "mean_f0": np.nan, #(not a number)
            "median_f0": np.nan,
            "min_f0": np.nan,
            "max_f0": np.nan,
            "stdev_f0": np.nan,
            "voiced_ratio": 0.0 #not being voiced
        }
    return {
        #calculate statistical metrics across given df
        "mean_f0": float(f0_values.mean()),
        "median_f0": float(f0_values.median()),
        "min_f0": float(f0_values.min()),
        "max_f0": float(f0_values.max()),
        "stdev_f0": float(f0_values.std()),
        "voiced_ratio": len(f0_values) / len(df) if len(df) > 0 else 0.0
        #f0 values do not exist in unvoiced segments which is why it's "voiced" everytime there are f0 values, hence the calculation method
    }

def process_clip(clip_dir):
    clip_name = os.path.basename(clip_dir)
    audio_file = os.path.join(clip_dir, f"{clip_name}.wav")
    intervals_file = os.path.join(clip_dir, f"{clip_name}.csv")

    if not os.path.exists(audio_file) or not os.path.exists(intervals_file):
        print(f"Skipping {clip_name}: missing audio or intervals")
        return
    intervals_df = pd.read_csv(intervals_file)
    full_f0_df = extract_f0(audio_file, time_step=0.01)
    rows = []
    for idx, row in intervals_df.iterrows():
        start_sec = float(row["start_sec"])
        end_sec = float(row["end_sec"])
        interval_f0 = full_f0_df[
            (full_f0_df.time >= start_sec) &
            (full_f0_df.time < end_sec)
        ]
        stats = compute_f0_stats(interval_f0)
        rows.append({
            "interval_id": idx,
            "start_sec": start_sec,
            "end_sec": end_sec,
            **stats
        })

    output_file = os.path.join(clip_dir, "f0.csv")
    pd.DataFrame(rows).to_csv(output_file, index=False)

    print(f"Saved f0 results: {output_file}")

def main():
    for clip_name in os.listdir(SEGMENTS_DIR):
        if "booker" not in clip_name.lower():
            continue
        clip_dir = os.path.join(SEGMENTS_DIR, clip_name)
        if os.path.isdir(clip_dir):
            process_clip(clip_dir)

if __name__ == "__main__":
    main()
           