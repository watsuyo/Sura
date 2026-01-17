# WordWise‑AI: Universal EPUB Annotator 📚✨

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)

**Generate “Word Wise” style English‑to‑English hints for any EPUB book using an LLM.**

> **Why this project?**
> The official Kindle *Word Wise* is handy, but it is:
> - **Random** – easy words get hints while truly difficult ones are skipped.
> - **Locked‑down** – iPhone/iPad Kindle apps hide the feature.
> - **Monolingual & static** – you cannot control the difficulty or language.
>
> **WordWise‑AI** solves those pain points by injecting context‑aware annotations directly into the EPUB file, making them work in Apple Books, Kindle, Kobo, and any other EPUB‑compatible reader.

---

## ✨ Key Features

- **LLM‑powered precision** – Uses any OpenAI‑compatible endpoint (OpenAI, Azure, Sakura, etc.) to generate a short Japanese ruby reading (1‑5 characters) for each selected word.
- **Statistical filtering** – `wordfreq` Zipf scores filter out common words; only genuinely difficult vocabulary is annotated.
- **Universal compatibility** – The output is a plain EPUB with embedded CSS, readable on iOS, Android, and desktop readers.
- **Fast & cheap** – Async processing with deduplication reduces the number of API calls dramatically.

---

## 🚀 Quick Start

### 1️⃣ Install

```bash
git clone https://github.com/your-username/WordWise-AI.git
cd WordWise-AI
pip install -r requirements.txt
```

### 2️⃣ Set **generic** environment variables (BYOK – Bring Your Own Key)

| Variable | Meaning | Example |
|----------|---------|---------|
| `API_KEY` | Your secret key for any OpenAI‑compatible service | `export API_KEY="sk‑xxxxxxx"` |
| `API_BASE_URL` *(optional)* | Base URL of the service (defaults to the official OpenAI endpoint) | `export API_BASE_URL="https://api.example.com/v1"` |
| `API_MODEL` *(optional)* | Model to use – defaults to `gpt‑4o‑mini` (widely available) | `export API_MODEL="gpt‑4o‑mini"` |

> **Backward‑compatibility** – Existing variables such as `OPENAI_API_KEY`, `SAKURA_API_KEY`, `OPENAI_MODEL`, `MODEL_NAME`, etc., are still recognised, but the generic names are preferred.

### 3️⃣ Run the CLI

```bash
python main.py input_book.epub output_wordwise.epub
```

The script prints per‑chapter annotation counts, e.g.:

```
[chapter_001.xhtml] 23 ruby annotations added
[chapter_002.xhtml] 17 ruby annotations added
...
Success: Processed EPUB saved to output_wordwise.epub
```

### 4️⃣ Read the result

- **Apple Books (iOS/macOS)** – AirDrop the `.epub` to your device and open it.
- **Kindle app** – Send the file via *Send‑to‑Kindle*; the annotations are baked into the book.
- **Kobo / other readers** – Open the file directly.

---

## ⚙️ Advanced Configuration

- **Difficulty threshold** – Adjust `DIFFICULTY_THRESHOLD` in `processor.py` (default 3.8). Lower → fewer words; raise → more words.
- **Batch size & concurrency** – Tweak `MAX_BATCH_SIZE` and `CONCURRENT_REQUESTS` for faster processing or stricter rate‑limit compliance.

---

## 🤝 Contributing

Feel free to open issues or submit pull requests. Possible enhancements:

- GUI front‑end (Tkinter, Streamlit, etc.)
- Support for PDF → EPUB conversion before annotation
- Additional language pairs or custom prompts

All contributions follow the MIT license.

---

## 📄 License

MIT License – see the `LICENSE` file.

---

*Disclaimer: Use this tool only with DRM‑free books you legally own.*
