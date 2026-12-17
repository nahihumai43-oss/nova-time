import os
import urllib.request
from pathlib import Path

DEFAULT_URL = 'https://df6d.short.gy/sbos.m3u'
url = os.getenv('PLAYLIST_URL', '').strip() or DEFAULT_URL
if not url.startswith(('https://', 'http://')):
    raise SystemExit('PLAYLIST_URL must begin with https:// or http://')

req = urllib.request.Request(url, headers={
    'User-Agent': 'Mozilla/5.0 (compatible; M3URefresh/1.0)',
    'Accept': 'audio/x-mpegurl, application/vnd.apple.mpegurl, text/plain, */*',
})
try:
    with urllib.request.urlopen(req, timeout=45) as response:
        data = response.read().decode('utf-8-sig')
except Exception as e:
    raise SystemExit(f'Playlist download failed; existing output preserved: {e}')

lines = data.splitlines(keepends=True)
if not lines or not lines[0].strip().startswith('#EXTM3U'):
    raise SystemExit('Invalid M3U playlist; existing output preserved')

starts = [i for i, line in enumerate(lines) if line.lstrip().startswith('#EXTINF:')]
if len(starts) < 2:
    raise SystemExit('Fewer than two channels; existing output preserved')

# Preserve #EXTM3U header, delete the first #EXTINF block and its stream URL.
result = ''.join(lines[:starts[0]] + lines[starts[1]:])
output = Path('playlist.m3u')
tmp = output.with_suffix('.tmp')
tmp.write_text(result, encoding='utf-8')
tmp.replace(output)
print(f'Original channels: {len(starts)}; removed first channel; saved: {len(starts)-1}')
