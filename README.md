# Video Query Agent

This project is a comprehensive video analysis tool that answers questions about a video's content. It leverages multiple AI and processing libraries to understand both the audio and visual elements of a video, and enriches its understanding with real-time web search results.

## How It Works

The agent performs a multi-step analysis:

1.  **Video and Audio Processing**: Extracts the audio track using `MoviePy` and determines the video's frames per second (FPS) with `OpenCV`.
2.  **Audio Transcription**: The extracted audio is transcribed into a timestamped text using OpenAI's `Whisper` model.
3.  **Visual Analysis**: The script extracts sample frames from the video for visual context.
4.  **Subject Identification**: It uses the Gemini model to analyze the transcript and video frames to identify the main subject of the video.
5.  **Dynamic Web Search**: The identified subject is then used as a query for a web search using the `duckduckgo-search` library to gather additional, up-to-date information.
6.  **Final Answer Synthesis**: The Gemini model synthesizes a final, comprehensive answer using the user's question, the audio transcript, the video frames, and the context from the web search results.

## Features

*   **Audio Transcription**: Converts spoken words in the video into text.
*   **Visual Content Analysis**: Can identify objects and scenes from the video frames.
*   **Contextual Web Search**: Dynamically searches the web for more information about the video's subject.
*   **Multi-modal Answering**: Combines audio, visual, and web data to provide detailed answers.

## Web Search Implementation

The web search functionality is currently implemented using the `duckduckgo-search` library. This library is free and does not require an API key, making it easy to get started.

However, for more robust and reliable web search results, especially in a production environment, it is recommended to use the official **Google Custom Search JSON API**. This requires setting up a Google Cloud Project and obtaining an API key. You can find more information on how to do this in the [Google Cloud documentation](https://developers.google.com/custom-search/v1/overview).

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

3.  **Install Dependencies**: Install all the required Python packages from the `requirements.txt` file:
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

1.  **Run the Streamlit app**:
    ```bash
    streamlit run app.py
    ```

2.  **Upload your video file** and **ask a question** in the web interface.

3.  Click the **"Get Answer"** button to start the analysis. The answer will be displayed on the page.