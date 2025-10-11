import google.generativeai as genai
from video_processor import process_video, extract_frames
from audio_processor import transcribe_audio
import os
from dotenv import load_dotenv
import PIL.Image
from googlesearch import search

# Load environment variables from .env file
load_dotenv()

# Configure the Gemini API key
api_key = os.environ.get("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY not found. Please set it in your environment or a .env file.")
genai.configure(api_key=api_key)

def get_answer(video_path, question):
    """
    Answers a question about a video using a transcript, video frames, and web search.

    Args:
        video_path (str): The path to the video file.
        question (str): The question to answer.

    Returns:
        str: The text response from the Gemini API.
    """
    print("Processing video...")
    fps, audio_path = process_video(video_path)
    print(f"Video FPS: {fps}")
    print(f"Extracted audio to: {audio_path}")

    print("Transcribing audio...")
    transcript = transcribe_audio(audio_path)
    print("Transcription complete.")

    print("Extracting frames...")
    frame_paths = extract_frames(video_path)
    print(f"Extracted {len(frame_paths)} frames.")

    # 1. Identify main subject
    print("Identifying main subject...")
    identification_prompt = "Analyze the provided transcript and video frames to identify the main subject of the video. Return only the name of the subject."
    prompt_parts = [identification_prompt]
    for frame_path in frame_paths:
        prompt_parts.append(PIL.Image.open(frame_path))
    
    model = genai.GenerativeModel('gemini-2.0-flash')
    response = model.generate_content(prompt_parts)
    main_subject = response.text.strip()
    print(f"Main subject identified: {main_subject}")

    # 2. Web Search
    print(f"Searching for '{main_subject}'...")
    search_urls = [url for url in search(main_subject, num_results=3)]
    print("Web search complete.")

    # 3. Generate final answer
    print("Generating final answer...")
    final_prompt_parts = [
        "You are an AI assistant that answers questions about a video. Use the provided transcript, video frames, and the content from the following URLs to answer the user's question.\n\n",
        "Transcript:\n"
    ]
    transcript_text = ""
    for segment in transcript:
        transcript_text += f"[{segment['start']:.2f}s - {segment['end']:.2f}s]: {segment['text']}\n"
    final_prompt_parts.append(transcript_text)
    
    if search_urls:
        final_prompt_parts.append(f"\nWeb Search Results from the following URLs (use their content to answer):\n")
        for url in search_urls:
            final_prompt_parts.append(f"- {url}\n")

    final_prompt_parts.append(f"\nQuestion: {question}\n\n")

    for frame_path in frame_paths:
        final_prompt_parts.append(PIL.Image.open(frame_path))

    response = model.generate_content(final_prompt_parts)
    print("Gemini API call complete.")

    # Clean up temporary files
    os.remove(audio_path)
    print(f"Removed temporary audio file: {audio_path}")
    for frame_path in frame_paths:
        os.remove(frame_path)
    print("Removed temporary frame files.")
    if os.path.exists("temp_frames") and not os.listdir("temp_frames"):
        os.rmdir("temp_frames")
        print("Removed temporary frames directory.")

    return response.text

if __name__ == '__main__':
    from pathlib import Path
    # TODO: Replace "test_video" with the name of your video file inside the "data" directory.
    video_file = Path("data") / "test_video"
    if video_file.exists():
        user_question = "What is the main subject of the video, and can you tell me more about it?"
        answer = get_answer(str(video_file), user_question)
        print("\n--- Gemini Answer ---")
        print(answer)
    else:
        print(f"Video file not found at: {video_file}")
