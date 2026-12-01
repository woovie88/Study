# study — 매일 일본어·영어 플래시카드

우또리 님의 매일 학습 카드를 폰에서 바로 열어보기 위한 고정 웹 주소입니다.

- 메인: https://woovie88.github.io/study/
- 일본어: https://woovie88.github.io/study/jp/
- 영어: https://woovie88.github.io/study/en/

## 구성

| 경로 | 내용 |
| --- | --- |
| `index.html` | 오늘의 일본어·영어로 들어가는 허브 (tools/render.py가 생성) |
| `jp/index.html` | 최신 일본어 플래시카드 (단어 30 · 문장 10 · 시험 10, Day 복습 드롭다운 포함) |
| `en/index.html` | 최신 영어 플래시카드 |
| `tools/render.py` | `downloads/*_days.json`의 마지막 Day를 읽어 허브와 각 페이지를 갱신 |
| `update.sh` | 카드 HTML 재생성 → 사이트 갱신 → 커밋·푸시 |

## 매일 갱신

```sh
sh study-site/update.sh
```

GitHub Pages(`main` 브랜치 루트)가 1분 안에 새 내용을 배포합니다.
