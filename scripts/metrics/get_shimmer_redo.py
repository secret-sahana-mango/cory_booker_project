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
        50,
        500 #these r NOT the standard male value sbut i can ask to fix them
    )
    try:
        if call(point_process, "Get number of points") < 11: #lowered this from 10 bc no shimmer values were appearing; test if this works now
            return np.nan, np.nan
        #consecutive cycle variation
        local_shimmer = call([segment, point_process], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
        apq11_shimmer = call([segment, point_process], "Get shimmer (apq11)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
        return local_shimmer, apq11_shimmer
    except parselmouth.PraatError:
        return np.nan, np.nan
    

def process_clip(clip_dir):
    clip_name = os.path.basename(clip_dir)
    audio_file = os.path.join(clip_dir, f"{clip_name}.wav")
    #will create a df out of this
    intervals_file = os.path.join(clip_dir, f"{clip_name}.csv")
    intervals_df = pd.read_csv(intervals_file)
    sound = parselmouth.Sound(audio_file)
    rows = []

#iterate thru through list of intervals!
    for idx, row in intervals_df.iterrows():
        start_sec = float(row["start_sec"])
        end_sec = float(row["end_sec"])
        
        local_shimmer, apq11shimmer = compute_shimmer_for_interval(sound, start_sec, end_sec)
        rows.append({
            "interval_id": idx,
            "start_sec": start_sec,
            "end_sec": end_sec,
            "local_shimmer": local_shimmer,
            "apq11shimmer": apq11shimmer
        })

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
           