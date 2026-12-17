#!/usr/bin/env python3
"""Convert the public Amaira M3U playlist into a static GitHub JSON API."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

SOURCE_URL = "https://kashurstb.pages.dev/amairaM3u/vsbosv"
OUTPUT_PATH = Path("api/amaira.json")
ATTRIBUTE_RE = re.compile(r'([\w-]+)\s*=\s*(?:"([^"]*)"|([^\s]+))')


def split_extinf(payload: str) -> tuple[str, str]:
    """Split at first comma not enclosed by double quotes."""
    quoted = False
    for index, char in enumerate(payload):
        if char == '"':
            quoted = not quoted
        elif char == ',' and not quoted:
            return payload[:index], payload[index + 1:]
    return payload, ""


def parse_m3u(text: str) -> list[dict[str, str]]:
    if not text.lstrip('\ufeff \t\r\n').startswith('#EXTM3U'):
        raise ValueError("Upstream response is not an M3U playlist (#EXTM3U missing)")

    channels: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    pending: dict[str, str] | None = None

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith('#EXTINF:'):
            details, name = split_extinf(line[len('#EXTINF:'):])
            fields = {m.group(1).lower(): (m.group(2) if m.group(2) is not None else m.group(3)) for m in ATTRIBUTE_RE.finditer(details)}
            pending = {
                "id": fields.get("tvg-id", ""),
                "name": name.strip() or fields.get("tvg-name", ""),
                "logo": fields.get("tvg-logo", ""),
                "group": fields.get("group-title", ""),
            }
            continue
        if line.startswith('#'):
            continue
        if pending is None:
            continue
        scheme = urlparse(line).scheme.lower()
        if scheme not in ("http", "https"):
            pending = None
            continue
        key = (pending["name"], line)
        if key not in seen:
            seen.add(key)
            channels.append({**pending, "stream_url": line})
        pending = None

    if not channels:
        raise ValueError("No valid channels found, refusing to overwrite previous JSON")
    return channels


def download_m3u(url: str) -> str:
    req = Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; AmairaPlaylistJSON/1.0)",
        "Accept": "application/x-mpegURL, audio/x-mpegurl, text/plain, */*",
    })
    with urlopen(req, timeout=35) as response:
        data = response.read(20 * 1024 * 1024 + 1)
        if len(data) > 20 * 1024 * 1024:
            raise ValueError("M3U response is larger than 20 MiB")
        charset = response.headers.get_content_charset() or "utf-8"
        return data.decode(charset, errors="replace")


def save_json(output: Path, data: dict) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".amaira-", suffix=".tmp", dir=output.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(tmp_name, output)
    finally:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=SOURCE_URL)
    parser.add_argument("--output", default=str(OUTPUT_PATH))
    parser.add_argument("--input-file", help="Use local M3U for testing instead of fetching URL")
    args = parser.parse_args()

    text = Path(args.input_file).read_text(encoding="utf-8-sig") if args.input_file else download_m3u(args.source)
    channels = parse_m3u(text)
    payload = {
        "source": args.source,
        "updated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "total_channels": len(channels),
        "channels": channels,
    }
    save_json(Path(args.output), payload)
    print(f"Saved {len(channels)} channels into {args.output}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR: {exc}. Existing output left unchanged.", file=sys.stderr)
        sys.exit(1)
