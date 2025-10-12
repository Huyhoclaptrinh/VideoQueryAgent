import streamlit as st
from pathlib import Path
import tempfile
import controller
import os

st.title("EchoFrame: Video Analysis AI")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# File uploader and web search toggle
uploaded_file = st.file_uploader("Upload your video file", type=['mp4', 'mov'])
perform_web_search = st.toggle("Perform web search for additional context")

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "search_results" in message and message["search_results"]:
            with st.expander("Search Results"):
                for result in message["search_results"]:
                    st.write(f"**{result['title']}**")
                    st.write(result['href'])
                    st.write(result['body'])

# Accept user input
if prompt := st.chat_input("Ask a question about the video"):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Display assistant response in chat message container
    with st.chat_message("assistant"):
        if uploaded_file is not None:
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                video_path = tmp_file.name
            
            try:
                with st.spinner('Analyzing video... This may take a moment.'):
                    response_data = controller.get_answer(video_path, prompt, perform_web_search)
                
                response = response_data["answer"]
                search_results = response_data["search_results"]

                st.markdown(response)
                if search_results:
                    with st.expander("Search Results"):
                        for result in search_results:
                            st.write(f"**{result['title']}**")
                            st.write(result['href'])
                            st.write(result['body'])
                
                st.session_state.messages.append({"role": "assistant", "content": response, "search_results": search_results})

            except Exception as e:
                st.error(f"An error occurred: {e}")
            finally:
                if 'video_path' in locals() and os.path.exists(video_path):
                    os.remove(video_path)
        else:
            st.warning("Please upload a video file to ask a question.")
