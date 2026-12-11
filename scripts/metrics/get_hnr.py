import os
import numpy as np
import pandas as pd
import parselmouth
from parselmouth.praat import call

#Harmonic-noise ratio

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname((os.path.abspath(__file__)))))
SEGMENTS_DIR = os.path.join(BASE_DIR, "outputs", "segments")

def extract_hnr(audio_path):
    sound = parselmouth.Sound(audio_path)
    hnr = parselmouth.praat.call(sound, "To Harmonicity (cc)", 0.01, 75, 0.1, 1.0)
    times = hnr.xs()
    return pd.DataFrame({"time": times, "HNR": hnr.values.T.flatten()})
def compute_hnr_stats(df):
    hnr_values = df["HNR"]

    hnr_values = hnr_values[hnr_values > -190] #remove undefined values from dataframe

    if len(hnr_values) == 0:
        return {
            "mean_hnr": np.nan,
            "median_hnr": np.nan,
            "min_hnr": np.nan,
            "max_hnr": np.nan,
            "stdev_hnr": np.nan,
        }

    return {
        "mean_hnr": float(hnr_values.mean()),
        "median_hnr": float(hnr_values.median()),
        "min_hnr": float(hnr_values.min()),
        "max_hnr": float(hnr_values.max()),
        "stdev_hnr": float(hnr_values.std()),
    }

def process_clip(clip_dir):
    clip_name = os.path.basename(clip_dir)
    audio_file = os.path.join(clip_dir, f"{clip_name}.wav")
    intervals_file = os.path.join(clip_dir, f"{clip_name}.csv")

    if not os.path.exists(audio_file) or not os.path.exists(intervals_file):
        print(f"Skipping {clip_name}: missing audio or intervals")
        return
    intervals_df = pd.read_csv(intervals_file)
    full_f0_df = extract_hnr(audio_file)
    rows = []
    for idx, row in intervals_df.iterrows():
        start_sec = float(row["start_sec"])
        end_sec = float(row["end_sec"])
        interval_f0 = full_f0_df[
            (full_f0_df.time >= start_sec) &
            (full_f0_df.time < end_sec)
        ]
        stats = compute_hnr_stats(interval_f0)
        rows.append({
            "interval_id": idx,
            "start_sec": start_sec,
            "end_sec": end_sec,
            **stats
        })

    output_file = os.path.join(clip_dir, "hnr.csv")
    pd.DataFrame(rows).to_csv(output_file, index=False)

    print(f"Saved hnr results: {output_file}")

def main():
    for clip_name in os.listdir(SEGMENTS_DIR):
        if "booker" not in clip_name.lower():
            continue
        clip_dir = os.path.join(SEGMENTS_DIR, clip_name)
        if os.path.isdir(clip_dir):
            process_clip(clip_dir)

if __name__ == "__main__":
    main()
           