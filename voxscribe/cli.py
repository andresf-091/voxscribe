import argparse
import sys
import os
from .model import load_model
from .normalizer import normalize_transcript

def main():
    parser = argparse.ArgumentParser(
        description="VoxScribe: Out-of-the-box tool for normalizing video transcripts (removing timecodes, restoring punctuation & capitalization)."
    )
    parser.add_argument("input", help="Path to the input transcription file.")
    parser.add_argument("output", nargs="?", help="Path to the output file (required if --in-place is not specified).")
    parser.add_argument("-i", "--in-place", action="store_true", help="Overwrite the input file directly.")
    parser.add_argument("-l", "--lang", default="ru", choices=["ru", "en", "de", "es"], help="Language of the transcript (default: ru).")
    parser.add_argument("-p", "--paragraph-len", type=int, default=150, help="Minimum word count per paragraph (default: 150).")
    parser.add_argument("-c", "--context-words", type=int, default=15, help="Number of overlap context words (default: 15).")

    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: Input file '{args.input}' does not exist.", file=sys.stderr)
        sys.exit(1)

    if args.in_place:
        output_path = args.input
    elif args.output:
        output_path = args.output
    else:
        print("Error: Either specify an output file or use the --in-place (-i) flag.", file=sys.stderr)
        sys.exit(1)

    print("Loading resources (Silero Model)...")
    model, apply_te = load_model()

    print(f"Reading '{args.input}'...")
    with open(args.input, "r", encoding="utf-8") as f:
        lines = f.readlines()

    print("Normalizing transcript (this may take a few moments)...")
    result_text = normalize_transcript(
        lines, 
        apply_te, 
        lang=args.lang, 
        paragraph_len=args.paragraph_len, 
        context_words=args.context_words
    )

    print(f"Writing output to '{output_path}'...")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(result_text)

    print("VoxScribe: Successfully completed!")

if __name__ == "__main__":
    main()
