import argparse
from pathlib import Path
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
from collections import defaultdict
import subprocess
import numpy as np

ALLOWED_EXTENSIONS: set[str] = {".jpg", ".jpeg", ".png"}
TIMESTAMP_TZ: str = "Asia/Kolkata"


def get_total_image_count(base_path: str) -> int:
    base_dir = Path(base_path)

    if not base_dir.exists():
        print(f"Path '{base_path}' does not exist")
        return 0

    total: int = 0
    for file in base_dir.rglob("*"):
        if file.suffix not in ALLOWED_EXTENSIONS:
            continue
        total += 1

    return total


def get_datetime_to_file_map(base_path: str) -> dict[date, list[Path]]:
    base_dir = Path(base_path)
    datetime_to_file_map: dict[date, list[Path]] = defaultdict(list)

    if not base_dir.exists():
        print(f"Path '{base_path}' does not exist")
        return {}

    for file in base_dir.rglob("*"):
        if file.suffix not in ALLOWED_EXTENSIONS:
            continue

        modification_timestamp: float = file.stat().st_mtime
        modification_datetime: date = datetime.fromtimestamp(
            modification_timestamp, tz=ZoneInfo(TIMESTAMP_TZ)
        ).date()

        datetime_to_file_map[modification_datetime].append(file)

    return datetime_to_file_map


def merge_adjacent_days(
    datetime_to_file_map: dict[date, list[Path]],
) -> dict[date, list[Path]]:
    for date_key in list(datetime_to_file_map):
        yesterday = date_key - timedelta(days=1)

        if yesterday not in datetime_to_file_map:
            continue

        datetime_to_file_map[yesterday].extend(datetime_to_file_map[date_key])
        datetime_to_file_map.pop(date_key)

    return datetime_to_file_map


def run_slideshow(
    image_paths: list[Path],
    delay_seconds: float = 3.0,
    fullscreen: bool = True,
):
    cmd = ["feh", "-D", str(delay_seconds), "-Z", "-B", "black"]

    if fullscreen:
        cmd.append("-F")

    # Convert all Path objects to strings safely
    str_paths = [str(p) for p in image_paths]
    cmd.extend(str_paths)

    subprocess.run(cmd)


def start_slideshow(base_path: str) -> None:
    total_images: int = get_total_image_count(base_path)
    datetime_to_file_map = get_datetime_to_file_map(base_path)

    if not datetime_to_file_map:
        return

    datetime_to_file_map = merge_adjacent_days(datetime_to_file_map)

    datetime_keys = list(datetime_to_file_map.keys())
    list_of_paths = list(datetime_to_file_map.values())

    denominator = np.sqrt([len(paths) for paths in list_of_paths]).sum()
    probabilities = [np.sqrt(len(paths)) / denominator for paths in list_of_paths]

    rng = np.random.default_rng()
    dates = rng.choice(datetime_keys, size=total_images, p=probabilities)
    all_paths = []
    for date in dates:
        file = rng.choice(datetime_to_file_map[date], size=1)
        all_paths.append(file[0])

    run_slideshow(all_paths)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--base-path",
        required=True,
        help="Base path containing the photos to do slideshow over. Images recursively searched under this path",
    )

    args = parser.parse_args()

    start_slideshow(args.base_path)
