import streamlit as st
import requests
import os
import json
from typing import Optional

OPENROUTER_URL = "https://api.openrouter.ai/v1/chat/completions"
MODEL_NAME = "stepfun/step-3.5-flash:free"


def find_file_upwards(filename: str, start_dir: Optional[str] = None, max_levels: int = 6) -> Optional[str]:
    """Search for `filename` in `start_dir` and parent directories up to `max_levels`.
    Returns absolute path if found, otherwise None.
    """
    if start_dir is None:
        start_dir = os.getcwd()
    current = os.path.abspath(start_dir)
    for _ in range(max_levels + 1):
        candidate = os.path.join(current, filename)
        if os.path.exists(candidate):
            return candidate
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
    return None


def load_api_key(filename: str = "api_key.txt") -> str:
    # 1) environment variable (explicit)
    env_key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPENROUTER_KEY")
    if env_key:
        return env_key.strip()

    # 2) search for filename in cwd and parent directories
    path = find_file_upwards(filename)
    if path:
        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read().strip()
        except Exception:
            return ""

    return ""


def summarize_text(text: str, api_key: str, max_tokens: int = 300, temperature: float = 0.2) -> str:
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "user", "content": f"Please provide a concise, clear summary of the following text:\n\n{text}"}
        ],
        "max_tokens": max_tokens,
        "temperature": temperature,
    }

    resp = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=60)
    try:
        resp.raise_for_status()
    except requests.HTTPError as e:
        raise RuntimeError(f"API request failed: {resp.status_code} {resp.text}") from e

    data = resp.json()
    try:
        return data["choices"][0]["message"]["content"].strip()
    except Exception:
        return json.dumps(data, indent=2)


def main():
    st.set_page_config(page_title="Text Summarizer", layout="centered")
    st.title("Text Summarizer (OpenRouter + Streamlit)")

    api_key = load_api_key("api_key.txt")
    if not api_key:
        st.error("No API key found. Put it in 'api_key.txt' in the project root or set the 'OPENROUTER_API_KEY' environment variable.")
        st.stop()

    st.sidebar.header("Settings")
    max_tokens = st.sidebar.slider("Max tokens (summary length)", 50, 1024, 300)
    temperature = st.sidebar.slider("Temperature (creativity)", 0.0, 1.0, 0.2, 0.05)

    st.write("Paste or type the text you want summarized below.")
    user_text = st.text_area("Input text", height=300)

    if st.button("Summarize"):
        if not user_text.strip():
            st.warning("Please provide some text to summarize.")
        else:
            with st.spinner("Contacting OpenRouter and generating summary..."):
                try:
                    summary = summarize_text(user_text, api_key, max_tokens=max_tokens, temperature=temperature)
                    st.subheader("Summary")
                    st.write(summary)
                    with st.expander("Raw API response (for debugging)"):
                        st.json({"model": MODEL_NAME})
                except Exception as e:
                    st.error(f"Error: {e}")


if __name__ == "__main__":
    main()
