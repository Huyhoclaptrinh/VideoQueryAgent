import streamlit as st
import google.generativeai as genai
from video_processor import process_video, extract_frames
from audio_processor import transcribe_audio
import os
from dotenv import load_dotenv
import PIL.Image
from brave import Brave
import requests
from bs4 import BeautifulSoup
import logging
import warnings

# Configure logging
logging.basicConfig(level=logging.INFO)

# Load environment variables from .env file
load_dotenv()

# Configure the Gemini API key
api_key = os.environ.get("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY not found. Please set it in your environment or a .env file.")
genai.configure(api_key=api_key)

# Configure the Brave API key
brave_api_key = os.environ.get("BRAVE_API_KEY")
if not brave_api_key:
    raise ValueError("BRAVE_API_KEY not found. Please set it in your environment or a .env file.")

def get_answer(video_path, question, perform_web_search):
    """
    Answers a question about a video using a transcript, video frames, and optionally web search.

    Args:
        video_path (str): The path to the video file.
        question (str): The question to answer.
        perform_web_search (bool): Whether to perform a web search for additional context.

    Returns:
        dict: A dictionary containing the answer and the search results.
    """
    logging.info("Starting get_answer function")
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

    # 1. Generate video summary
    print("Generating video summary...")
    summary_prompt_parts = [
        "Summarize the following video transcript and frames. Identify the main subject and key events.\n\n",
        "Transcript:\n"
    ]
    transcript_text = ""
    for segment in transcript:
        transcript_text += f"[{segment['start']:.2f}s - {segment['end']:.2f}s]: {segment['text']}\n"
    summary_prompt_parts.append(transcript_text)
    for frame_path in frame_paths:
        with PIL.Image.open(frame_path) as img:
            summary_prompt_parts.append(img.copy())
    
    model = genai.GenerativeModel('gemini-2.0-flash')
    video_summary = model.generate_content(summary_prompt_parts).text
    print(f"Video summary: {video_summary}")

    search_results_list = []
    search_content = ""
    if perform_web_search:
        # 2. Web Search
        print("Generating search query...")
        search_query = model.generate_content(["Generate a concise search query to find information about this question:", question]).text.strip()
        print(f"Searching for '{search_query}'...")
        brave = Brave(api_key=brave_api_key)
        search_results = brave.search(q=search_query, count=5)
        print("Web search complete.")

        # Fetch and clean content from search results
        for result in search_results.web.results:
            try:
                # Ignoring SSL errors for debugging purposes
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    response = requests.get(result.url, timeout=10, verify=False)
                soup = BeautifulSoup(response.text, 'html.parser')
                main_content = soup.find('main') or soup.find('article') or soup.find('div', {'id': 'content'}) or soup.body
                if main_content:
                    body = main_content.get_text("\n", strip=True)
                    search_content += body + "\n\n"
                    search_results_list.append({
                        'title': result.title,
                        'href': result.url,
                        'body': body
                    })
            except requests.RequestException as e:
                print(f"Error fetching {result.url}: {e}")

    # 3. Generate final answer
    print("Generating final answer...")
    final_prompt = f"You are an AI assistant. Use the following video summary and web search results to answer the user's question.\n\nVideo Summary:\n{video_summary}\n\nWeb Search Results:\n{search_content}\n\nQuestion: {question}"

    response = model.generate_content(final_prompt)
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

    return {"answer": response.text, "search_results": search_results_list}
