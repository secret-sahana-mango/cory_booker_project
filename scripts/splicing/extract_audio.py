from moviepy.editor import VideoFileClip, AudioFileClip

#Extract audio from video and save as WAV
def extract_audio(video_file, output_audio_file):
    video = VideoFileClip(video_file)
    audio = video.audio
    audio.write_audiofile(output_audio_file, codec="pcm_s16le")  # 16-bit WAV
    print(f"Extracted audio to {output_audio_file}")
