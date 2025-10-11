# Video Query Agent

This project is a comprehensive video analysis tool that answers questions about a video's content. It leverages multiple AI and processing libraries to understand both the audio and visual elements of a video, and enriches its understanding with real-time web search results.

## How It Works

The agent performs a multi-step analysis:

1.  **Video and Audio Processing**: Extracts the audio track using `MoviePy` and determines the video's frames per second (FPS) with `OpenCV`.
2.  **Audio Transcription**: The extracted audio is transcribed into a timestamped text using OpenAI's `Whisper` model.
3.  **Visual Analysis**: The script extracts sample frames from the video for visual context.
4.  **Subject Identification**: It uses the Gemini model to analyze the transcript and video frames to identify the main subject of the video.
5.  **Dynamic Web Search**: The identified subject is then used as a query for a web search using the `googlesearch-python` library to gather additional, up-to-date information.
6.  **Final Answer Synthesis**: The Gemini model synthesizes a final, comprehensive answer using the user's question, the audio transcript, the video frames, and the context from the web search results.

## Features

*   **Audio Transcription**: Converts spoken words in the video into text.
*   **Visual Content Analysis**: Can identify objects and scenes from the video frames.
*   **Contextual Web Search**: Dynamically searches the web for more information about the video's subject.
*   **Multi-modal Answering**: Combines audio, visual, and web data to provide detailed answers.

## Setup

1.  **Clone the repository** (optional):
    ```bash
    git clone <repository_url>
    cd <repository_directory>
    ```

2.  **Create a virtual environment** (recommended):
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install Dependencies**: Install all the required Python packages from the cleaned-up `requirements.txt` file:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up your API Key**: You'll need a Google API Key for the Gemini API.
    *   Create a new file named `.env` in the root of the project.
    *   Add your API key to the file like this:
        ```
        GOOGLE_API_KEY="your_api_key_here"
        ```

## Usage

1.  **Place your video file**: Put your video file inside the `data` directory.

2.  **Edit the controller script**: Open `controller.py` and find the following line at the bottom of the file:
    ```python
    # TODO: Replace "test_video" with the name of your video file inside the "data" directory.
    video_file = Path("data") / "test_video"
    ```
    Change `"test_video"` to the name of your video file (e.g., `"my_awesome_video.mp4"`). You can also change the `user_question` variable on the next line to ask a different question.

3.  **Run the script**: Execute the `controller.py` script from your terminal.
    ```bash
    python3 controller.py
    ```

The script will then perform the full analysis and print the final answer to the console.