import os
import numpy as np
import pandas as pd
import parselmouth
from parselmouth.praat import call

#shimmer
#directories stored to get each segment
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname((os.path.abspath(__file__)))))
SEGMENTS_DIR = os.path.join(BASE_DIR, "outputs", "segments")

#This function does what the name suggests...
    #Params: The interval length, the clip
    #Output: Df []
def compute_shimmer_for_interval(sound, start_sec, end_sec):
    segment = sound.extract_part(
        from_time=start_sec,
        to_time=end_sec,
        preserve_times=False
    )

#shimmer requires convert to point process first (what is this?)
    point_process = call(
        segment,
        "To PointProcess (periodic, cc)",
        75,
        300 #these r the standard male value sbut i can ask to fix them
    )
    try:
        if call(point_process, "Get number of points") < 5: #lowered this from 10 bc no shimmer values were appearing; test if this works now
            return np.nan
        shimmer = parselmouth.praat.call([segment, point_process], "Get shimmer (local)", 0.0001, 0.02, 1.3, 1.6)
    except parselmouth.PraatError:
        shimmer=np.nan
    
    return shimmer

def process_clip(clip_dir):
    clip_name = os.path.basename(clip_dir)
    audio_file = os.path.join(clip_dir, f"{clip_name}.wav")
    #will create a df out of this
    intervals_file = os.path.join(clip_dir, f"{clip_name}.csv")
    intervals_df = pd.read_csv(intervals_file)
    sound = parselmouth.Sound(audio_file)

    WINDOW = 0.4
    HOP = 0.1
    rows = [] #append to this

#iterate thru through list of intervals!
    for idx, row in intervals_df.iterrows():
        start_sec = float(row["start_sec"])
        end_sec = float(row["end_sec"])

        t = start_sec
        while t + WINDOW <= end_sec:
            shimmer = compute_shimmer_for_interval(sound, t, t + WINDOW)
            rows.append({
                "interval_id": idx,
                "time_sec": t + WINDOW / 2,  # center time
                "local_shimmer": shimmer
            })
            t += HOP


    output_file = os.path.join(clip_dir, "shimmer.csv")
    pd.DataFrame(rows).to_csv(output_file, index=False)

    print(f"Saved shimmer results: {output_file}")

def main():
    #process each clip and run the sliding window code on it
    for clip_name in os.listdir(SEGMENTS_DIR):
        if "booker" not in clip_name.lower():
            continue
        clip_dir = os.path.join(SEGMENTS_DIR, clip_name)
        if os.path.isdir(clip_dir):
            process_clip(clip_dir)

if __name__ == "__main__":
    main()
           