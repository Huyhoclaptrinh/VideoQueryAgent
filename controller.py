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

def generate_video_summary(video_path):
    """
    Generates a textual summary of a video's transcript and sampled frames.

    Args:
        video_path (str): Path to the video file.

    Returns:
        str: Summary text describing the video content.
    """
    logging.info("Generating video summary")
    model = genai.GenerativeModel('gemini-2.0-flash')

    # Process video and generate summary
    fps, audio_path = process_video(video_path)
    transcript = transcribe_audio(audio_path)
    frame_paths = extract_frames(video_path)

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

    video_summary = model.generate_content(summary_prompt_parts).text
    logging.info("Video summary generated")
    return video_summary


def get_answer(video_path, question, perform_web_search, chat_history=None, precomputed_summary=None):
    """
    Answers a question about a video using a transcript, video frames, and optionally web search.

    Args:
        video_path (str): The path to the video file.
        question (str): The question to answer.
        perform_web_search (bool): Whether to perform a web search for additional context.
        chat_history (list, optional): A list of previous chat messages. Defaults to None.

    Returns:
        dict: A dictionary containing the answer and the search results.
    """
    logging.info("Starting get_answer function")
    model = genai.GenerativeModel('gemini-2.0-flash')

    if precomputed_summary is not None:
        video_summary = precomputed_summary
    else:
        print("Processing video...")
        video_summary = generate_video_summary(video_path)
        print(f"Video summary: {video_summary}")

    if not perform_web_search:
        # If no web search, answer from summary
        final_prompt = f"Answer the user's question based on the provided video summary.\n\nVideo Summary:\n{video_summary}\n\nQuestion: {question}"
        answer = model.generate_content(final_prompt).text.strip()
        return {"answer": answer, "search_results": []}

    # If web search is enabled
    search_results_list = []
    search_content = ""
    
    search_query_prompt = f"""You are a search query generator. Your task is to generate a concise web search query that is likely to yield relevant results for the user's question, given the context of the video summary. The query should be a few keywords. Do not generate a long text or a list of suggestions.

Video Summary: {video_summary}

Question: {question}"""
    search_query = model.generate_content(search_query_prompt).text.strip()
    if not search_query:
        search_query = question
    print(f"Generated search query: {search_query}")
    print(f"Searching for '{search_query}'...")
    brave = Brave(api_key=brave_api_key)
    # Request more results to increase recall; we'll cap later
    search_results_raw = brave.search(q=search_query, count=8, result_filter="web", raw=True)
    print("Web search complete.")

    # Fetch and clean content from search results
    fetched = 0
    for result in search_results_raw.get("web", {}).get("results", []):
        if fetched >= 6:  # hard cap to keep prompt size manageable
            break
        url = result.get("url")
        title = result.get("title")
        snippet = result.get("description") or ""
        body_text = ""
        try:
            headers = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                response = requests.get(url, timeout=12, verify=False, headers=headers)
            if response.ok and 'text' in response.headers.get('Content-Type', ''):
                soup = BeautifulSoup(response.text, 'html.parser')
                # try main/article/content, else use body
                main_content = soup.find('main') or soup.find('article') or soup.find('div', {'id': 'content'}) or soup.body
                if main_content:
                    body_text = main_content.get_text("\n", strip=True)
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")

        # fallback to snippet if body missing or too short
        content_piece = body_text if body_text and len(body_text) > 200 else snippet
        if not content_piece:
            continue

        # truncate per-result content to avoid overload
        content_piece = content_piece[:1200]
        search_content += f"Title: {title}\nURL: {url}\n{content_piece}\n\n"
        search_results_list.append({
            'title': title,
            'href': url,
            'body': content_piece
        })
        fetched += 1

    # 3. Generate final answer
    print("Generating final answer...")

    final_prompt = f"""You are an expert AI assistant. Your task is to answer the user's question based on the provided video summary and web search results.
First, use the video summary to understand the context of the question.
Then, use the web search results to find the specific information the user is asking for.
If the answer is in the web search results, provide it.
If the answer is not in the web search results, use the information from the video summary to provide a partial answer and explain your reasoning.
If you cannot answer the question at all, explain why.

Video Summary:
{video_summary}

Web Search Results:
{search_content}

Question: {question}

Answer:
"""

    answer = model.generate_content(final_prompt).text.strip()
    print(f"Search query: {search_query} | results included: {len(search_results_list)}")

    return {"answer": answer, "search_results": search_results_list}