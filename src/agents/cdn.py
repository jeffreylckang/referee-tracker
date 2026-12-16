"""
Shared request headers for cdn.nba.com.

The CDN returns 403 unless requests look like they come from nba.com:
a Firefox User-Agent plus an nba.com Referer. Chrome User-Agents are rejected.
Older Firefox versions also get rejected, so bump the version if 403s return.
Source: swar/nba_api PR #716 (Oct 2026).
"""

CDN_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:158.0) Gecko/20100101 Firefox/158.0",
    "Referer": "https://www.nba.com/",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
}
