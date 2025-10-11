import whisper

def transcribe_audio(audio_path):
    """
    Transcribes an audio file using Whisper.

    Args:
        audio_path (str): The path to the audio file.

    Returns:
        list: A list of dictionaries with 'start', 'end', and 'text' for each segment.
    """
    model = whisper.load_model("base")
    result = model.transcribe(audio_path)
    return result["segments"]
