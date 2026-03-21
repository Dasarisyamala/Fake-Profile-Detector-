import argparse
import os

from instagram_data import collect_and_save_dataset

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUTPUT = os.path.join(BASE_DIR, "datasets", "instagram_collected.csv")


def _load_usernames(path):
    usernames = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            username = line.strip()
            if not username or username.startswith("#"):
                continue
            usernames.append(username)
    return usernames


def main():
    parser = argparse.ArgumentParser(
        description="Collect public Instagram profile stats and save dataset rows."
    )
    parser.add_argument(
        "--usernames-file",
        required=True,
        help="Text file with one username per line.",
    )
    parser.add_argument(
        "--label",
        type=int,
        choices=[0, 1],
        required=True,
        help="Label for all fetched users (0=genuine, 1=fake).",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help="Output CSV path (default: datasets/instagram_collected.csv).",
    )
    parser.add_argument(
        "--sleep",
        type=float,
        default=0.8,
        help="Delay in seconds between profile requests.",
    )
    parser.add_argument(
        "--replace",
        action="store_true",
        help="Overwrite output file instead of appending.",
    )

    args = parser.parse_args()
    usernames = _load_usernames(args.usernames_file)
    if not usernames:
        print("No usernames found in input file.")
        return

    saved_count = collect_and_save_dataset(
        usernames=usernames,
        label=args.label,
        output_path=args.output,
        sleep_seconds=args.sleep,
        append=not args.replace,
    )

    print(f"Fetched and saved {saved_count} profiles to: {args.output}")


if __name__ == "__main__":
    main()
