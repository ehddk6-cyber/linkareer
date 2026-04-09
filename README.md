# Linkareer crawler

This folder contains the standalone Linkareer crawler scripts and their local data files.

## Quick start

If `python` or `pip` is not installed, run the scripts with `uv`:

```bash
cd /root/ai/selfintro_mvp/linkareer
uv run --with selenium --with webdriver-manager --with pandas python linkareer_upgrade_2.py
uv run --with selenium --with webdriver-manager --with pandas python daily_scraper.py
```

## Files

- `linkareer_crawler.py`: basic test crawler
- `linkareer_upgrade.py`: incremental crawler variant
- `linkareer_upgrade_2.py`: main incremental crawler with resume support
- `daily_scraper.py`: daily wrapper that avoids duplicate same-day runs
- `linkareer.csv`: accumulated crawl result
- `last_run_date.txt`, `scraper_log.log`: daily run state files

## Notes

- All scripts now read and write files relative to this folder, so they can be executed from any working directory.
- The crawler updates `linkareer.csv` in place and will merge any legacy `linkareer_results.csv` data on startup.
- `daily_scraper.py` stores its run state in `last_run_date.txt` next to the script so it works on Windows as well as Linux.
- Dependencies are listed in `requirements.txt` for users who prefer `pip`.
