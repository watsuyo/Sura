import os
# ---------------------------------------------------------------------------
# Universal LLM Client Configuration (2026 Standard)
# ---------------------------------------------------------------------------
# This tool is designed to be "provider agnostic". It works with ANY AI service
# that follows the OpenAI API standard.
#
# Supported Providers:
#   1. Official OpenAI: Works with GPT-5, o1, GPT-4o, or latest available.
#   2. High-Speed Inference: Groq, Cerebras, DeepSeek (for sub-second latency).
#   3. Local/Edge AI: Ollama, vLLM, LM Studio (Llama 4, Mistral, etc.).
#
# To use a specific provider, simply set the environment variables:
#   - API_KEY
#   - API_BASE_URL
#   - API_MODEL
# ---------------------------------------------------------------------------
import re
import json
import asyncio
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup
from typing import List, Tuple, Dict
from wordfreq import zipf_frequency
from openai import AsyncOpenAI
from tqdm.asyncio import tqdm

# --- Configuration ---
# 3.8 excludes top ~8,000 frequent words. 
# In 2026, language models are cheaper, so we can afford to process more context.
DIFFICULTY_THRESHOLD = 3.8
MAX_BATCH_SIZE = 20
CONCURRENT_REQUESTS = 10  # Increased concurrency for 2026 network standards

class WordWiseProcessor:
    def __init__(self):
        """Initialize the async LLM client with universal configuration.

        The processor looks for the following environment variables **in order**:

        1. **Standard / Universal Variables (Recommended)**
           - ``API_KEY``      : Your secret API key.
           - ``API_BASE_URL`` : The endpoint URL.
                                (e.g. "https://api.openai.com/v1" or local "http://localhost:11434/v1")
           - ``API_MODEL``    : The specific model ID to use.
                                (e.g. "gpt-5-turbo", "gpt-4o", "llama-4-70b", "mixtral-latest")

        2. **Legacy Fallbacks**
           - ``OPENAI_API_KEY``
           - ``OPENAI_BASE_URL``
           - ``OPENAI_MODEL``

        If no valid API configuration is found, a RuntimeError is raised.
        """
        # ------------------------------------------------------------
        # 1. Prefer the generic, service-agnostic variables
        # ------------------------------------------------------------
        self.api_key = os.getenv("API_KEY") or os.getenv("OPENAI_API_KEY")
        
        self.api_base = (
            os.getenv("API_BASE_URL")
            or os.getenv("OPENAI_BASE_URL")
            or "https://api.openai.com/v1"
        )
        
        # Default to a model that is likely to exist or be aliased in 2026
        self.model = (
            os.getenv("API_MODEL")
            or os.getenv("OPENAI_MODEL")
            or "gpt-4o" # Assumed to be the "reliable standard" in 2026
        )

        if not self.api_key:
            raise RuntimeError(
                "API key not found. Please set 'API_KEY' or 'OPENAI_API_KEY' in the environment."
            )

        # Initialize the client. This works with any OpenAI-compatible endpoint.
        self.client = AsyncOpenAI(api_key=self.api_key, base_url=self.api_base)
        self.cache: Dict[str, str] = {}
        self.semaphore = asyncio.Semaphore(CONCURRENT_REQUESTS)

    def is_difficult(self, word: str) -> bool:
        """Filter words based on frequency threshold and naming conventions."""
        lower = word.lower()
        if len(word) <= 3: return False

        freq = zipf_frequency(lower, "en")
        # Ignore common words and extreme outliers/noise
        if freq >= DIFFICULTY_THRESHOLD or freq < 1.0:
            return False

        # Exclude capitalized words (likely proper nouns)
        if word[0].isupper():
            return False
        return True

    async def get_annotations_batch(self, candidates: List[Tuple[str, str]]) -> Dict[str, str]:
        """Fetch ultra-concise definitions from the LLM."""
        if not candidates: return {}

        items_str = "\n".join([f"- Word: {w}, Context: {s}" for w, s in candidates])

        # Prompt tuned for 2026-era models which are better at following strict JSON constraints
        prompt = (
            "Task: Provide ultra-short English definitions (max 3-4 words) for the words below.\n"
            "Constraint: Keep it simple and context-aware. No synonyms lists. Lowercase only.\n"
            "Format: Return ONLY a raw JSON object. No markdown, no prose.\n"
            f"Items:\n{items_str}"
        )

        async with self.semaphore:
            try:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are a concise vocabulary assistant for ESL learners."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0
                )
                content = response.choices[0].message.content.strip()
                # Clean up markdown code blocks if present
                content = re.sub(r"```(?:json)?\n?|\n?```", "", content).strip()
                match = re.search(r"\{.*\}", content, re.DOTALL)
                return json.loads(match.group()) if match else {}
            except Exception:
                return {}

    async def process_all_words(self, all_candidates: List[Tuple[str, str]]):
        """Deduplicate words to minimize API overhead."""
        unique_map = {}
        for word, context in all_candidates:
            w_lower = word.lower()
            if w_lower not in unique_map:
                unique_map[w_lower] = (word, context)

        unique_list = list(unique_map.values())
        batches = [unique_list[i:i + MAX_BATCH_SIZE] for i in range(0, len(unique_list), MAX_BATCH_SIZE)]

        if not batches:
            return

        tasks = [self.get_annotations_batch(b) for b in batches]
        results = await tqdm.gather(*tasks, desc=f"Processing {len(unique_list)} unique tokens", unit="batch")

        for res in results:
            if isinstance(res, dict):
                self.cache.update({w.lower(): h for w, h in res.items()})

    def apply_ruby(self, html: str) -> str:
        """Inject ruby tags and link the external stylesheet."""
        soup = BeautifulSoup(html, "html.parser")

        if soup.head:
            link_tag = soup.new_tag("link", rel="stylesheet", type="text/css", href="../styles/ruby.css")
            soup.head.append(link_tag)

        # Targeting only raw text nodes, excluding meta tags and existing ruby elements
        text_nodes = [t for t in soup.find_all(string=True)
                      if t.parent.name not in ['script', 'style', 'ruby', 'rt', 'title']]

        # Sort by length descending to prevent partial matches in longer words
        sorted_words = sorted(self.cache.keys(), key=len, reverse=True)

        for node in text_nodes:
            new_content = str(node)
            changed = False
            for word_key in sorted_words:
                hint = self.cache[word_key]
                if not hint: continue

                pattern = re.compile(r'\b(' + re.escape(word_key) + r')\b', re.IGNORECASE)
                if pattern.search(new_content):
                    # Wrap the word with ruby/rt tags
                    new_content = pattern.sub(f'<ruby>\\1<rt>{hint}</rt></ruby>', new_content)
                    changed = True

            if changed:
                node.replace_with(BeautifulSoup(new_content, "html.parser"))

        return str(soup)

async def process_epub_async(input_path: str, output_path: str):
    """Main async entry point for EPUB processing."""
    processor = WordWiseProcessor()
    book = epub.read_epub(input_path)
    inject_css(book)

    # Filter document items for processing
    items = [i for i in book.get_items() if i.get_type() == ebooklib.ITEM_DOCUMENT]
    all_candidates = []

    print(f"Scanning document structure (Threshold: {DIFFICULTY_THRESHOLD})...")
    for item in items:
        html = item.get_content().decode('utf-8', errors='ignore')
        soup = BeautifulSoup(html, "html.parser")
        text = soup.get_text()
        sentences = re.split(r'(?<=[.!?])\s+', text)
        for sent in sentences:
            words = re.findall(r'\b[A-Za-z]+\b', sent)
            for word in words:
                if processor.is_difficult(word):
                    all_candidates.append((word, sent[:100].strip()))

    await processor.process_all_words(all_candidates)

    print("Finalizing EPUB reconstruction...")
    for item in items:
        html = item.get_content().decode('utf-8', errors='ignore')
        item.set_content(processor.apply_ruby(html).encode('utf-8'))

    epub.write_epub(output_path, book)
    print(f"Success: Processed EPUB saved to {output_path}")

def process_epub(input_path: str, output_path: str):
    asyncio.run(process_epub_async(input_path, output_path))

def inject_css(book):
    """Styles the ruby annotations for readability and prevents layout overlap."""
    css_content = """
    ruby {
        ruby-position: over;
        -webkit-ruby-position: before;
    }
    rt {
        font-size: 0.55em;
        color: #444;
        display: block;
        line-height: 1.1;
        text-align: center;
        font-family: "Segoe UI", Roboto, sans-serif;
        font-weight: normal;
        max-width: 8em;
        white-space: normal;
        margin-bottom: 2px;
    }
    """
    css_item = epub.EpubItem(uid="ruby_style", file_name="styles/ruby.css", media_type="text/css", content=css_content)
    book.add_item(css_item)
