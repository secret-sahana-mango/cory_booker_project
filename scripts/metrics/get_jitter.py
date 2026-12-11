import os
import numpy as np
import pandas as pd
import parselmouth
from parselmouth.praat import call

#Jitter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname((os.path.abspath(__file__)))))
SEGMENTS_DIR = os.path.join(BASE_DIR, "outputs", "segments")

def compute_jitter_for_interval(sound, start_sec, end_sec):
    segment = sound.extract_part(
        from_time=start_sec,
        to_time=end_sec,
        preserve_times=False
    )
    print("new interval")

#jitter requires convert to point process first (what is this?)
    point_process = call(
        segment,
        "To PointProcess (periodic, cc)",
        60,
        300
    )

    try:
        if call(point_process, "Get number of points") < 10:
            return np.nan

        jitter = call(
            point_process,
            "Get jitter (local)",
            #these r default male params listed in github repo
            0,
            0,
            0.0001,
            0.02,
            1.3
        )
    except parselmouth.PraatError:
        jitter=np.nan
    
    return jitter

def process_clip(clip_dir):
    clip_name = os.path.basename(clip_dir)
    audio_file = os.path.join(clip_dir, f"{clip_name}.wav")
    intervals_file = os.path.join(clip_dir, f"{clip_name}.csv")
    sound = parselmouth.Sound(audio_file)
    WINDOW=.4
    HOP=0.1

    if not os.path.exists(audio_file) or not os.path.exists(intervals_file):
        print(f"Skipping {clip_name}: missing audio or intervals")
        return
    intervals_df = pd.read_csv(intervals_file)
    rows = []

    #sliding window calculation
    for idx, row in intervals_df.iterrows():
        start_sec = float(row["start_sec"])
        end_sec = float(row["end_sec"])

        t = start_sec
        while t + WINDOW <= end_sec:
            jitter = compute_jitter_for_interval(sound, t, t + WINDOW)

            rows.append({
                "interval_id": idx,
                "time_sec": t + WINDOW / 2,  # center time
                "local_jitter": jitter
            })

            t += HOP

    output_file = os.path.join(clip_dir, "jitter.csv")
    pd.DataFrame(rows).to_csv(output_file, index=False)

    print(f"Saved jitter results: {output_file}")

def main():
    for clip_name in os.listdir(SEGMENTS_DIR):
        if "booker" not in clip_name.lower():
            continue
        clip_dir = os.path.join(SEGMENTS_DIR, clip_name)
        if os.path.isdir(clip_dir):
            process_clip(clip_dir)

if __name__ == "__main__":
    main()
           