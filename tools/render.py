#!/usr/bin/env python3
"""Refresh the GitHub Pages study site.

Copies the newest flashcard HTML for each language into jp/ and en/, then
rebuilds index.html (the hub) from the same day data, so one command keeps the
whole site on today's cards.

Run from anywhere:  python3 study-site/tools/render.py
"""
import datetime as dt
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent      # study-site/
WS = ROOT.parent                                            # workspace

LANGS = [
    {
        "key": "jp",
        "flag": "🇯🇵",
        "name": "일본어",
        "json": WS / "downloads" / "japanese_days.json",
        "html": "japanese_day{day}_flashcards.html",
        "accent": "#7c5cff",
        "soft": "#ece6ff",
    },
    {
        "key": "en",
        "flag": "🇺🇸",
        "name": "영어",
        "json": WS / "downloads" / "english_days.json",
        "html": "english_day{day}_flashcards.html",
        "accent": "#2563eb",
        "soft": "#e8f0fe",
    },
]

WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]


def korean_date(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return f"{d.month}월 {d.day}일 ({WEEKDAYS[d.weekday()]})"


def esc(s: str) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def card(lang: dict, day: dict) -> str:
    return f"""    <a class="card" href="./{lang['key']}/" style="--accent:{lang['accent']};--soft:{lang['soft']}">
      <div class="top">
        <span class="flag">{lang['flag']}</span>
        <span class="lang">{lang['name']}</span>
        <span class="badge">Day {day['day']}</span>
      </div>
      <p class="topic">{esc(day['label'])}</p>
      <p class="detail">{esc(day['topic'])}</p>
      <p class="meta">단어 {len(day['words'])} · 문장 {len(day['sentences'])} · 시험 {len(day.get('quiz') or [])}문제</p>
      <span class="go">열기 →</span>
    </a>"""


PAGE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="매일 공부">
<meta name="theme-color" content="#f6f5fa">
<meta name="format-detection" content="telephone=no">
<title>매일 공부 · 일본어 &amp; 영어</title>
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="icon" type="image/png" href="apple-touch-icon.png">
<style>
  :root { --bg:#f6f5fa; --card:#ffffff; --text:#1f1b2e; --muted:#6e6884; --line:#e8e3f3; }
  * { box-sizing:border-box; -webkit-tap-highlight-color:transparent; }
  html, body { margin:0; padding:0; }
  body {
    font-family:-apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "SF Pro Text", sans-serif;
    background:var(--bg); color:var(--text); min-height:100dvh;
    padding:calc(env(safe-area-inset-top) + 26px) 16px calc(env(safe-area-inset-bottom) + 24px);
    display:flex; justify-content:center;
  }
  main { width:100%; max-width:430px; }
  header { padding:0 4px 18px; }
  h1 { margin:0 0 6px; font-size:26px; letter-spacing:-0.4px; }
  .sub { margin:0; font-size:14px; color:var(--muted); }
  .card {
    display:block; text-decoration:none; color:inherit; background:var(--card);
    border:1px solid var(--line); border-radius:20px; padding:18px 18px 16px;
    margin-bottom:14px; box-shadow:0 6px 18px rgba(48,34,94,0.06);
    transition:transform .08s ease;
  }
  .card:active { transform:scale(0.985); }
  .top { display:flex; align-items:center; gap:8px; margin-bottom:10px; }
  .flag { font-size:22px; line-height:1; }
  .lang { font-size:15px; font-weight:600; color:var(--muted); }
  .badge {
    margin-left:auto; font-size:13px; font-weight:700; color:var(--accent);
    background:var(--soft); border-radius:999px; padding:5px 11px;
  }
  .topic { margin:0 0 4px; font-size:21px; font-weight:700; letter-spacing:-0.3px; }
  .detail { margin:0 0 10px; font-size:14px; line-height:1.45; color:var(--muted); }
  .meta { margin:0 0 12px; font-size:13px; color:var(--accent); font-weight:600; }
  .go { display:inline-block; font-size:15px; font-weight:700; color:var(--accent); }
  .hint {
    margin:6px 4px 0; font-size:12.5px; line-height:1.6; color:var(--muted);
    border-top:1px solid var(--line); padding-top:14px;
  }
</style>
</head>
<body>
<main>
  <header>
    <h1>매일 공부</h1>
    <p class="sub">[[DATE_KR]] · Day [[DAY]]</p>
  </header>
[[CARDS]]
  <p class="hint">
    매일 새벽 5시에 오늘 자로 바뀝니다.<br>
    지난 날 복습은 각 페이지 위쪽 <b>Day [[DAY]] ▾</b> 를 눌러 고르세요.
  </p>
</main>
</body>
</html>
"""


def main() -> int:
    cards = []
    newest = None
    for lang in LANGS:
        if not lang["json"].exists():
            print(f"missing {lang['json']}", file=sys.stderr)
            return 1
        days = json.loads(lang["json"].read_text(encoding="utf-8"))
        day = days[-1]
        src = WS / "downloads" / lang["html"].format(day=day["day"])
        print(f"{lang['key']}: Day {day['day']} ({day['date']}) source={src}")
        if src.exists():
            (ROOT / lang["key"]).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, ROOT / lang["key"] / "index.html")
        else:
            print(f"  warning: {src} not found, keeping existing page", file=sys.stderr)
        cards.append(card(lang, day))
        if newest is None or days[-1]["day"] >= newest["day"]:
            newest = day

    page = (PAGE
            .replace("[[CARDS]]", "\n".join(cards))
            .replace("[[DATE_KR]]", korean_date(newest["date"]))
            .replace("[[DAY]]", str(newest["day"])))
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"wrote {ROOT/'index.html'} (Day {newest['day']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
