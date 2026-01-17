# main.py
"""Command-line interface for the Word Wise EPUB annotation tool.

Usage:
    python main.py INPUT_EPUB OUTPUT_EPUB

The script loads the input EPUB, processes it with the core pipeline defined in
`processor.py`, and writes the annotated EPUB to the given output path.
"""

import argparse
import sys
from pathlib import Path

# Import the processing function from the local module.
from processor import process_epub


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Add Word Wise ruby annotations to an EPUB.")
    parser.add_argument(
        "input_epub",
        type=Path,
        help="Path to the source EPUB file to be processed.",
    )
    parser.add_argument(
        "output_epub",
        type=Path,
        help="Path where the annotated EPUB will be written.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    # Basic validation
    if not args.input_epub.is_file():
        sys.stderr.write(f"Error: input EPUB '{args.input_epub}' does not exist.\n")
        return 1
    if args.output_epub.exists():
        sys.stderr.write(f"Warning: output file '{args.output_epub}' already exists and will be overwritten.\n")
    # Run the processing pipeline
    try:
        process_epub(str(args.input_epub), str(args.output_epub))
    except Exception as e:
        sys.stderr.write(f"Processing failed: {e}\n")
        return 1
    print(f"Successfully created annotated EPUB: {args.output_epub}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
