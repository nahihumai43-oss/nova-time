# AMAIRA M3U to JSON — GitHub Actions (every 6 hours)

Fetches `https://kashurstb.pages.dev/amairaM3u/vsbosv`, converts M3U to JSON at `api/amaira.json`, skips the `AMARIA INFO` entry, and keeps only `channels` at the top level. Each channel has `id`, `name`, `logo`, `group`, and `stream_url`.

## Setup

1. Upload `generate_amaira.py` and `.github/workflows/amaira_6h.yml` to the root of your GitHub repository (preserve paths).
2. Enable Actions and give workflow **Read and write permissions** under **Settings → Actions → General** if required.
3. Go to **Actions → Update AMAIRA JSON Every 6 Hours → Run workflow** to generate the first JSON.
4. Schedule is every 6 hours at `00:17, 06:17, 12:17, 18:17 UTC` (5:47 AM, 11:47 AM, 5:47 PM, 11:47 PM IST), subject to GitHub Actions scheduling delays.

## Run locally (Windows PowerShell)

```powershell
py -3.11 -m pip install requests; if ($LASTEXITCODE -eq 0) { py -3.11 generate_amaira.py }
```

The output becomes available at:

`https://raw.githubusercontent.com/USERNAME/REPO/main/api/amaira.json`

Make sure you have the necessary rights to redistribute playlist information and streams.
