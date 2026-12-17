import os
import urllib.request
from pathlib import Path

url = os.environ['PLAYLIST_URL']
with urllib.request.urlopen(url, timeout=45) as response:
    data = response.read().decode('utf-8-sig')
lines = data.splitlines(keepends=True)
if not lines or not lines[0].strip().startswith('#EXTM3U'):
    raise SystemExit('Invalid M3U; existing output preserved')
starts = [i for i, line in enumerate(lines) if line.lstrip().startswith('#EXTINF:')]
if len(starts) < 2:
    raise SystemExit('Fewer than two entries; existing output preserved')
result = ''.join(lines[:starts[0]] + lines[starts[1]:])
output = Path('playlist.m3u')
tmp = output.with_suffix('.tmp')
tmp.write_text(result, encoding='utf-8')
tmp.replace(output)
print(f'Removed first entry; remaining: {len(starts)-1}')
