import cv2
from moviepy.editor import VideoFileClip
import os

def process_video(video_path):
    """
    Processes a video to extract FPS and audio.

    Args:
        video_path (str): The path to the video file.

    Returns:
        tuple: A tuple containing the FPS (float) and the path to the extracted audio file (str).
    """
    # Get FPS using OpenCV
    video = cv2.VideoCapture(video_path)
    fps = video.get(cv2.CAP_PROP_FPS)
    video.release()

    # Extract audio using MoviePy
    video_clip = VideoFileClip(video_path)
    audio_path = "temp_audio.mp3"
    video_clip.audio.write_audiofile(audio_path)
    video_clip.close()

    return fps, audio_path

def extract_frames(video_path, num_frames=5):
    """
    Extracts frames from a video file.

    Args:
        video_path (str): The path to the video file.
        num_frames (int): The number of frames to extract.

    Returns:
        list: A list of paths to the extracted frame images.
    """
    video = cv2.VideoCapture(video_path)
    total_frames = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_indices = [int(i) for i in (total_frames / (num_frames + 1) * (j + 1) for j in range(num_frames))]

    frame_paths = []
    temp_dir = "temp_frames"
    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir)

    for i, frame_index in enumerate(frame_indices):
        video.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ret, frame = video.read()
        if ret:
            frame_path = os.path.join(temp_dir, f"frame_{i}.jpg")
            cv2.imwrite(frame_path, frame)
            frame_paths.append(frame_path)

    video.release()
    return frame_paths
