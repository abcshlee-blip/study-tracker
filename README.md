# 공부 시간 관리 · by 이성현

하루 공부 시간을 **아침 / 오전 / 점심 / 오후 / 저녁** 다섯 칸으로 나눠 기록하고,
일일 목표(기본 6시간)와 최근 7·14일 추이를 한눈에 보는 앱입니다.
기록은 기기 브라우저(localStorage)에 저장되고, JSON 백업·CSV 내보내기로 옮길 수 있습니다.

- 앱: https://abcshlee-blip.github.io/study-tracker/
- 설치: 폰 브라우저에서 주소를 연 뒤 **홈 화면에 추가** → 앱 아이콘(공부시간)으로 실행
- PWA: `manifest.json` + `sw.js` (오프라인에서도 마지막 화면이 열립니다)

## 파일

| 파일 | 설명 |
| --- | --- |
| `index.html` | 앱 본체 (단일 파일, 외부 라이브러리 없음) |
| `manifest.json` | 앱 이름·아이콘·테마 (standalone) |
| `sw.js` | 서비스 워커 — 프리캐시 + 네트워크 우선, 오프라인 폴백 |
| `icon-192.png` / `icon-512.png` / `apple-touch-icon.png` / `favicon.ico` | 앱 아이콘 |
| `icon-preview.png` | 아이콘 미리보기(라이트/다크, 여러 크기) |
| `tools/make_icons.py` | 아이콘 생성 스크립트 (Pillow) |

`main`은 원본 소스, `gh-pages`는 GitHub Pages에 게시되는 배포본입니다.
