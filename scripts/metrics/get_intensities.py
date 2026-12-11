# get_intensities.py
import os
import numpy as np
import pandas as pd
import parselmouth
from parselmouth.praat import call

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname((os.path.abspath(__file__)))))
SEGMENTS_DIR = os.path.join(BASE_DIR, "outputs", "segments")

def extract_intensity(audio_path, f0_min=75, f0_max=500, time_step=0.01):
    sound = parselmouth.Sound(audio_path)
    intensity = sound.to_intensity()
    times = intensity.xs()
    intensity_values = intensity.values.T.flatten()
    return pd.DataFrame({"time": times, "intensity": intensity_values})

def compute_intensity_stats(df):
    """Compute summary statistics from a raw F0 DataFrame."""
    intensities = df["intensity"].dropna()
    if len(intensities) == 0:
        return {
            "mean_int": np.nan, #(not a number)
            "median_int": np.nan,
            "min_int": np.nan,
            "max_int": np.nan,
            "stdev_int": np.nan,
        }
    return {
        #calculate statistical metrics across given df
        "mean_int": float(intensities.mean()),
        "median_int": float(intensities.median()),
        "min_int": float(intensities.min()),
        "max_int": float(intensities.max()),
        "stdev_int": float(intensities.std()),
    }

def process_clip(clip_dir):
    clip_name = os.path.basename(clip_dir)
    audio_file = os.path.join(clip_dir, f"{clip_name}.wav")
    intervals_file = os.path.join(clip_dir, f"{clip_name}.csv")

    if not os.path.exists(audio_file) or not os.path.exists(intervals_file):
        print(f"Skipping {clip_name}: missing audio or intervals")
        return
    intervals_df = pd.read_csv(intervals_file)
    full_f0_df = extract_intensity(audio_file, time_step=0.01)
    rows = []
    for idx, row in intervals_df.iterrows():
        start_sec = float(row["start_sec"])
        end_sec = float(row["end_sec"])
        interval_f0 = full_f0_df[
            (full_f0_df.time >= start_sec) &
            (full_f0_df.time < end_sec)
        ]
        stats = compute_intensity_stats(interval_f0)
        rows.append({
            "interval_id": idx,
            "start_sec": start_sec,
            "end_sec": end_sec,
            **stats
        })

    output_file = os.path.join(clip_dir, "intensities.csv")
    pd.DataFrame(rows).to_csv(output_file, index=False)

    print(f"Saved intensity results: {output_file}")

def main():
    for clip_name in os.listdir(SEGMENTS_DIR):
        if "booker" not in clip_name.lower():
            continue
        clip_dir = os.path.join(SEGMENTS_DIR, clip_name)
        if os.path.isdir(clip_dir):
            process_clip(clip_dir)

if __name__ == "__main__":
    main()
           