# Acoustic Analysis of Extreme Vocal Loading During Senator Cory Booker’s 25-Hour Floor Speech

_Collaborative speech-science project with Northwestern University’s SoundBrain Lab (Manuscript in preparation for the Journal of the Acoustical Society of America)._

## Overview slides
<table>
  <tr>
    <td width="500px">

https://github.com/user-attachments/assets/29d61258-e62d-4ad0-a05a-b2a1c4b6d991

  </td>
  </tr>
</table>


## Background & research objective

Occupational voice users (including teachers, lawyers, and politicians) experience heavy cumulative stress on their vocal folds (known as _vocal loading_). Most existing vocal loading studies take place in controlled lab settings lasting 15 minutes to ≈3.75 hours, which does not reflect longer real-world speaking events and does not provide insights into how brief recovery breaks affect the voice over time.

To study vocal fatigue at an extreme scale, we used Senator Cory Booker’s March 31 to April 1, 2025 US Senate floor speech as a natural dataset. Because Senate rules did not allow him to sit down or take restroom breaks during the filibuster, the recording gave us a rare, continuous sample of prolonged vocal demand in a natural environment. The full broadcast lasted 25 hours, 5 minutes, and 59 seconds, containing roughly 13 hours (over 48,000 seconds) of active speaking time. Throughout the speech, Booker periodically yielded for questions from 35 Democratic colleagues. These interruptions created brief opportunities for vocal rest and hydration, and they occurred more frequently during the second half of the speech. Using this speech as a natural case study, this project investigates _**how prolonged vocal loading alters acoustic voice markers over time**_.

## Python data-handling pipeline

Working with a 25-hour multi-speaker broadcast recording introduced memory bottlenecks, timestamp drift, and overlapping voices from floor interjections. I wrote a modular Python pipeline to isolate Booker's active speech and extract time-series acoustic biomarkers across the recording.

- First, the scripts in **scripts/splicing/** implement the audio segmentation and speaker isolation.
  - **extract_audio.py** retrieves just the waveform audio from the Senate floor recording we obtained.
  - **split_intervals.py** splits the raw broadcast into smaller chunks for easier processing, while still keeping track of the exact cumulative timestamps.
  - **split_segments.py** and **del.py** filter out pauses and questions from other senators.
  - This leaves us with a continuous, compressed timeline of Booker's active phonation from 0 to roughly 48,000 seconds.
- Second, the scripts in scripts/metrics/ extract frame-level and interval-level acoustic features using praat-parselmouth, pandas, and NumPy.
  - **get_f0.py** pulls mean fundamental frequency and pitch range
  - **get_hnr.py**, get_jitter.py, and get_shimmer_redo.py measure Harmonics-to-Noise Ratio, local jitter, and shimmer to track vocal fold perturbation.
- Finally, get_intensities.py and analysis/notes.ipynb compute vocal intensity, Cepstral Peak Prominence, formant dispersion, speech rate in syllables per second, and vowel formant spaces.

## Preliminary findings & visualizations

Because our full statistical modeling is currently being finalized for manuscript submission, the raw audio files and manuscript text are not hosted in this repository. The plots below summarize the primary acoustic trends we observed across compressed active speech time, with vertical red lines marking floor breaks and dark blue curves showing a 60-window moving average:

- **Mean F0** stayed fairly steady for the first 8 hours (around 28,000 to 30,000 seconds) of active speech before it started to rise steadily through the end of the broadcast, which matched our hypothesis of increased laryngeal tension under a sustained vocal load, whereas the **F0 range** remained comparatively stable throughout.

  <img width="500" alt="image"  src="https://github.com/user-attachments/assets/0fc48417-00b0-4dca-9b1c-c1b6399f9d1e" />


- Both **Cepstral Peak Prominence** (hovering near a 7 dB moving average) and **Harmonics-to-Noise Ratio** (staying around 14 to 16 dB) generally remained consistent across all 13 hours of active speaking.

  <img width="500" alt="image" src="https://github.com/user-attachments/assets/cd745693-2f4b-4985-932a-b983430a481f" />

- **Formant dispersion**, **local jitter**, and **speech rate** all remained steady throughout the speech. Additionally, **quadrilateral vowel space area** did not change significantly over the speech; however, the ratio of the first formant range to the second formant range increased, suggesting a change in the vocal tract configuration under vocal load.

  <img width="500" alt="image"  src="https://github.com/user-attachments/assets/f7727ec1-3b81-48b0-bd97-fa5a9e18a5b3" />
  <img width="500" alt="image"  src="https://github.com/user-attachments/assets/eef4eeca-4c19-4e18-8e54-03a178ae2c71" />

- To test whether procedural breaks actually helped his voice recover, we modeled the **Temporal Response Function (TRF)** of mean F0 following a break. The curve shows an immediate drop in pitch peaking roughly 300 to 400 seconds after a break begins, followed by a gradual climb back upward as his speech resumes, evidencing short-term physiological recovery during floor breaks.

  <img width="500" alt="image"  src="https://github.com/user-attachments/assets/6c56b3c5-fc2b-40ac-952f-98afa46c3219" />


## Repository contents
- figures/: summary acoustic time-series and TRF plots
- analysis/notes.ipynb: exploratory data analysis, vowel quadrilaterals, and speaker embedding visualizations
- scripts/splicing/: broadcast extraction, time-indexed chunking, and speaker-isolation scripts (extract_audio.py, split_intervals.py, split_segments.py, del.py)
- scripts/metrics/: Parselmouth feature-extraction scripts for F0, HNR, intensity, jitter, and shimmer (get_f0.py, get_hnr.py, get_intensities.py, get_jitter.py, get_shimmer_redo.py)

## Team & acknowledgments
- This project was conducted in collaboration with Dr. Zhe-chen Guo and Northwestern University’s SoundBrain Lab (Department of Communication Sciences and Disorders).
- My role was to design and implement the main Python data-handling pipeline. This included the tasks of initial audio acquisition, clean audio segmentation, filtering for a single speaker, extracting acoustic features via Parselmouth, and generating preliminary acoustic visualizations. (I also conducted the initial literature review.) More advanced statistical modeling is currently being finalized alongside lab collaborators.
