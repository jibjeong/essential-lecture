# Essential 강의록 사이트

ChatGPT 활용 Hands-on 실습 강의록을 웹사이트로 만든 프로젝트입니다. 같은 내용을 두 가지 디자인으로 제공합니다.

| 주소 | 버전 |
| --- | --- |
| `/` (`site/index.html`) | 일반판. 처음 보는 분, 어르신용 |
| `/game.html` | 게임판. 픽셀아트, 스테이지 클리어 |

## 폴더 구조

```
src/content.html      강의 내용 전체. 여기만 고치면 두 버전에 함께 반영됩니다.
src/normal.*          일반판 디자인(CSS)과 동작(JS)
src/game.*            게임판 디자인(CSS)과 동작(JS)
src/deck.*            강의 슬라이드 넘기기 화면
site/                 배포되는 폴더. index.html, game.html은 build.py가 만듭니다.
site/img/             실습 화면 캡처
site/slides/          강의 슬라이드(PDF 한 쪽당 이미지 한 장, 001.webp부터)
site/files/           내려받는 실습 데이터. build.py의 FILES 목록과 맞춰야 합니다.
site/fonts/           게임판 픽셀 글꼴 Galmuri (SIL OFL 1.1)
build.py              빌드 스크립트
```

## 내용 고치기

1. `src/content.html`을 고칩니다. 단원 하나가 `<section class="lesson" id="...">` 하나입니다.
2. `python3 build.py`를 실행합니다. `site/index.html`과 `site/game.html`이 새로 만들어집니다.
3. 커밋하고 `main`에 푸시합니다. 푸시하면 자동으로 다시 배포됩니다.

Claude Code에 "3번 실습에 이 내용 추가해줘"처럼 말로 시켜도 됩니다. 이 README를 읽고 같은 순서로 작업합니다.

### 자주 하는 수정

- **화면 캡처 추가**: 이미지를 `site/img/`에 넣고 `content.html`에 `<figure class="shot"><img src="img/파일이름.webp" alt="설명" loading="lazy"></figure>`를 넣습니다.
- **프롬프트 상자 추가**: 기존 `<div class="prompt">…</div>` 블록을 복사해 문구만 바꿉니다.
- **단원 추가**: 기존 `<section class="lesson">` 하나를 복사해 `id`, `data-nav`, `data-num`을 바꿉니다. 목차와 이전/다음 버튼은 자동으로 만들어집니다.
- **슬라이드 교체**: PDF를 쪽별 이미지로 바꿔 `site/slides/001.webp`, `002.webp`… 로 넣습니다. 빼고 싶은 쪽은 파일을 지우면 됩니다. 번호가 비어도 됩니다.

## 공개 전 확인

- 슬라이드 63쪽(실제 EMR 화면)은 환자 정보가 보여서 이 저장소에 넣지 않았습니다.
- 메신저·메일 캡처, 다른 사람의 사진이 있는 슬라이드가 있습니다. 공개 범위에 맞는지 확인하세요.
- 검색엔진에 잡히지 않도록 `noindex`와 `robots.txt`를 넣었습니다. 주소를 아는 사람은 누구나 볼 수 있습니다.

## 배포

`site/` 폴더가 그대로 웹사이트입니다. 정적 파일만 있어서 어느 호스팅에나 올릴 수 있습니다.

- **GitHub Pages (현재 방식)**: `main`에 푸시하면 `.github/workflows/pages.yml`이 사이트를 다시 만들어 `gh-pages` 브랜치에 올리고, GitHub Pages가 그 브랜치를 서비스합니다. 주소는 https://jmleetpl.github.io/essential-lecture/ 입니다. 저장소 Settings → Pages의 Source가 "Deploy from a branch", 브랜치가 `gh-pages` / `(root)`여야 합니다.
- **Vercel / Netlify**: 저장소를 연결하고 Build command `python3 build.py`, Output directory `site`로 설정합니다. 비공개 저장소도 됩니다.

## 방문 통계

두 버전 모두 GoatCounter 통계 코드가 들어 있습니다(`build.py`의 `COUNTER`). 쿠키를 쓰지 않고, 목차 아래에 누적 숫자(“방문자 N · 조회 N”)가 작게 표시됩니다. 이 표시는 GoatCounter 설정의 “Allow adding visitor counts on your website”가 켜져 있어야 나옵니다. 날짜별 방문자 수는 https://essential-lecture.goatcounter.com/ 에 로그인해서 봅니다.

## claude.ai 아티팩트 버전

`python3 build.py artifact`를 실행하면 `out/`에 아티팩트용 파일 두 개가 만들어집니다(글꼴 내장, 버전 전환 링크가 아티팩트 주소).
