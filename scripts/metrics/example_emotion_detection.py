#CODE DIRECTLY COPIED FROM PARSELMOUTH EXAMPLE USAGE LIBRARY
import os
import parselmouth

#load speech recordings from specified directory
def load_audio_files(directory):
    audio_files = []
    for filename in os.listdir(directory):
        if filename.endswith(".wav"):
            audio_files.append(os.path.join(directory, filename))
    return audio_files

def extract_features(audio_file):
    sound = parselmouth.Sound(audio_file)
    pitch = sound.to_pitch()
    intensity = sound.to_intensity()

    pitch_mean = pitch.get_mean()
    pitch_min = pitch.get_minimum()
    pitch_max = pitch.get_maximum()
    intensity_mean = intensity.get_mean()

    point_process = parselmouth.praat.call(sound, "To PointProcess (periodic, cc)", 75, 500)
    jitter = parselmouth.praat.call(point_process, "Get jitter (local)", 0.0001, 0.02, 0.02, 1.3)
    shimmer = parselmouth.praat.call([sound, point_process], "Get shimmer (local)", 0.0001, 0.02, 1.3, 1.6)
    hnr = parselmouth.praat.call(sound, "Get harmonicity (cc)", 0.01, 75, 0.1, 1.0)

    return {
        "pitch_mean": pitch_mean,
        "pitch_min": pitch_min,
        "pitch_max": pitch_max,
        "intensity_mean": intensity_mean,
        "jitter": jitter, #A measure of the slight, rapid variation in the period (duration) of consecutive vocal fold vibrations. High jitter is associated with roughness or hoarseness in the voice.
        "shimmer": shimmer, #A measure of the slight, rapid variation in the amplitude (intensity/loudness) of consecutive vocal fold vibrations. High shimmer is also associated with a rough or breathy voice quality.
        "hnr": hnr #Harmonic-to-Noise Ratio (HNR): A measure of the ratio of the energy of the harmonic (periodic) part of the voice signal to the energy of the aperiodic (noisy) part. A high HNR indicates a clear, strong voice, while a low HNR suggests a breathy or noisy voice. 
    }

