# Text Summarizer (OpenRouter + Streamlit)

This project provides a single-file Streamlit web app (`app.py`) that summarizes user-provided text using the OpenRouter model `stepfun/step-3.5-flash:free`.

Usage

1. Put your OpenRouter API key in the file `api_key.txt` (single line, no extra spaces).
2. Install dependencies:

```bash
pip install streamlit requests
```

3. Run the app:

```bash
streamlit run app.py
```

Notes

- The app reads the API key from `api_key.txt` in the project root.
- The implementation is contained in a single Python file as requested.
- Replace the placeholder in `api_key.txt` with your real API key before running.
