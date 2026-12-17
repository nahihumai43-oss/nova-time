import json
import re
import sys
from pathlib import Path

import requests

SOURCE_URL = "https://kashurstb.pages.dev/amairaM3u/vsbosv"
OUTPUT_FILE = Path("api/amaira.json")
HEADERS = {"User-Agent": "Mozilla/5.0", "Accept": "*/*"}


def get_attribute(line, attribute):
    pattern = rf'{re.escape(attribute)}\s*=\s*"([^"]*)"'
    match = re.search(pattern, line, flags=re.IGNORECASE)
    return match.group(1).strip() if match else ""


def parse_m3u(content):
    channels = []
    current_info = None
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF:"):
            name = line.rsplit(",", 1)[-1].strip() if "," in line else ""
            current_info = {
                "id": get_attribute(line, "tvg-id"),
                "name": name,
                "logo": get_attribute(line, "tvg-logo"),
                "group": get_attribute(line, "group-title"),
                "stream_url": "",
            }
        elif line.startswith("#"):
            continue
        elif current_info is not None:
            current_info["stream_url"] = line
            if current_info["name"].casefold() == "amaria info":
                print("Skipped: AMARIA INFO")
            elif current_info["stream_url"].startswith(("http://", "https://")):
                channels.append(current_info)
            current_info = None
    return channels


def main():
    print("Fetching AMAIRA M3U playlist...")
    try:
        response = requests.get(SOURCE_URL, headers=HEADERS, timeout=60)
        response.raise_for_status()
        content = response.text.lstrip("\ufeff")
        if not content.lstrip().startswith("#EXTM3U"):
            raise ValueError("Invalid M3U playlist response")
        channels = parse_m3u(content)
        if not channels:
            raise ValueError("No valid channels found")
        output = {"channels": channels}
        OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
        temporary_file = OUTPUT_FILE.with_suffix(".json.tmp")
        with temporary_file.open("w", encoding="utf-8") as file:
            json.dump(output, file, ensure_ascii=False, indent=2)
            file.write("\n")
        temporary_file.replace(OUTPUT_FILE)
        print("JSON generated successfully!")
        print(f"Total channels: {len(channels)}")
        print(f"Output: {OUTPUT_FILE}")
    except Exception as error:
        print(f"ERROR: {error}")
        print("Previous JSON preserved.")
        sys.exit(1)


if __name__ == "__main__":
    main()
