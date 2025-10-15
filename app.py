from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
from pathlib import Path
import tempfile
import controller
import os

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me")
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024 * 1024  # 1GB upload limit


def get_chat_history():
    if "messages" not in session:
        session["messages"] = []
    return session["messages"]


@app.route("/", methods=["GET"])
def index():
    messages = get_chat_history()
    perform_web_search = session.get("perform_web_search", False)
    has_video = bool(session.get("video_path"))
    return render_template("index.html", messages=messages, perform_web_search=perform_web_search, has_video=has_video)


@app.route("/ask", methods=["POST"])
def ask():
    messages = get_chat_history()

    question = request.form.get("question", "").strip()
    perform_web_search = request.form.get("perform_web_search") == "on"
    session["perform_web_search"] = perform_web_search
    uploaded_file = request.files.get("video")

    if not question:
        flash("Please enter a question.", "warning")
        return redirect(url_for("index"))

    # Handle optional new upload; else reuse existing session video
    if uploaded_file and uploaded_file.filename != "":
        # If a previous session video exists, try to remove it
        prev_path = session.get("video_path")
        if prev_path and os.path.exists(prev_path):
            try:
                os.remove(prev_path)
            except OSError:
                pass

        filename = secure_filename(uploaded_file.filename)
        suffix = Path(filename).suffix or ".mp4"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
            uploaded_file.stream.seek(0)
            tmp_file.write(uploaded_file.read())
            session["video_path"] = tmp_file.name
            session.pop("video_summary", None)  # Invalidate old summary
        session.modified = True

    video_path = session.get("video_path")
    if not video_path or not os.path.exists(video_path):
        flash("Please upload a video file first.", "warning")
        return redirect(url_for("index"))

    messages.append({"role": "user", "content": question})
    session.modified = True
    try:
        # Precompute and cache summary if absent
        summary = session.get("video_summary")
        if not summary:
            summary = controller.generate_video_summary(video_path)
            session["video_summary"] = summary
            session.modified = True

        response_data = controller.get_answer(video_path, question, perform_web_search, messages, precomputed_summary=summary)
        response = response_data.get("answer", "")
        search_results = response_data.get("search_results", [])

        # Store only lightweight search results in session to avoid huge cookies
        slim_results = []
        for r in search_results[:3]:
            slim_results.append({
                "title": r.get("title"),
                "href": r.get("href")
            })

        messages.append({"role": "assistant", "content": response, "search_results": slim_results})
        # Cap chat history size to avoid session cookie overflow
        if len(messages) > 50:
            del messages[:-50]
        session.modified = True

        return redirect(url_for("index"))
    except Exception as e:
        flash(f"An error occurred: {e}", "danger")
        return redirect(url_for("index"))


@app.route("/reset", methods=["POST"]) 
def reset():
    session.pop("messages", None)
    # Clean session video file
    prev_path = session.pop("video_path", None)
    session.pop("video_summary", None)
    if prev_path and os.path.exists(prev_path):
        try:
            os.remove(prev_path)
        except OSError:
            pass
    flash("Conversation reset.", "info")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
