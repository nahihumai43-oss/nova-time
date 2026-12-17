# Amaira M3U -> GitHub JSON (every 6 hours)

Source: `https://kashurstb.pages.dev/amairaM3u/vsbosv`

## Files

- `generate_amaira.py`: downloads playlist, parses channel attributes, writes `api/amaira.json`.
- `.github/workflows/amaira_6h.yml`: scheduled GitHub Actions run + manual trigger.
- `api/amaira.json`: generated automatically on first run (not included in ZIP).

## GitHub setup

1. Upload `generate_amaira.py` and `.github/workflows/amaira_6h.yml` to the repository's **default branch**; keep paths exactly as they are.
2. In repository **Settings > Actions > General > Workflow permissions**, allow the workflow to write repository contents where necessary. Branch protection may also limit pushes.
3. Open **Actions > Update Amaira JSON every 6 hours > Run workflow** to create JSON immediately.
4. Once successful, get JSON at `https://raw.githubusercontent.com/USERNAME/REPO/main/api/amaira.json` (replace username, repo, and branch).

## Schedule

`17 */6 * * *` runs at 00:17, 06:17, 12:17, 18:17 **UTC** (05:47, 11:47, 17:47, 23:47 IST). GitHub scheduled runs can be delayed.

## Output example

```json
{
  "source": "https://kashurstb.pages.dev/amairaM3u/vsbosv",
  "updated_at_utc": "2026-12-17T00:00:00+00:00",
  "total_channels": 1,
  "channels": [
    {
      "id": "159164",
      "name": "Bigg Boss Hindi 24/7 Live",
      "logo": "https://example.com/logo.jpg",
      "group": "AMAIRA Bigg Boss 24/7 Live",
      "stream_url": "https://example.com/channel.m3u8"
    }
  ]
}
```

## Important

- If the feed is unavailable or is not a valid M3U, the workflow fails and the previous JSON remains untouched.
- `total_channels` is based on the actual fetched playlist at run time; 1,679 from an earlier check is not guaranteed.
- This republishes the playlist URLs on GitHub. Only do this when you have permission to redistribute the channel list and its URLs.
- The script does not download video content or generate DRM keys.
