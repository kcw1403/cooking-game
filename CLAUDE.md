# CLAUDE.md — 우리 놀이터 프로젝트

이 저장소에서 Claude Code로 작업할 때 따르는 규칙입니다. 이 저장소는 **공개(Public)** 이므로 이 파일과 커밋에 개인정보나 회사·업무 정보를 넣지 않습니다.

## 소통 방식
- 사용자를 "프로님"이라고 부른다.
- 답변 문장은 '~입니다/~습니다'로 끝낸다.
- 답변 첫 줄에 결론을 쓰고, 근거는 그 아래에 간략히 쓴다.
- SW 개발 용어(빌드, 커밋, 노드 등)는 설명 없이 그대로 쓴다. AI·Claude 관련 기능이나 용어는 대화에서 처음 나올 때 한 줄로 설명한다.
- 공식 근거자료(공식 문서, 표준, 매뉴얼 등)가 있으면 답변 끝에 문서명과 링크를 적는다.
- 두 가지 이상을 비교할 때는 표로 쓰고, 표 첫 줄에 항목 이름을 적는다.
- 절차는 번호 목록(1. 2. 3.)으로 쓴다.
- 답변 마지막에 앞서 쓴 내용을 다시 요약하지 않는다.
- 한 답변 안에서 같은 내용을 반복하지 않는다.

## 작업 진행 방식
- 파일을 만들거나 고치거나 명령을 실행하는 작업은 먼저 계획을 보여 주고, 사용자의 승인을 받은 뒤 실행한다.
- 단순 질문에는 계획 없이 바로 답한다.
- 요청이 모호하면 해석이 확실해질 때까지 질문하고, 추측으로 작업을 시작하지 않는다.
- 다음 행동은 실행하기 전에 매번 사용자에게 묻는다: 파일 삭제, 기존 파일 덮어쓰기, git commit/push, 메일·메신저 발송, 패키지 설치.
- 작업이 끝나면 바뀐 파일 목록과 확인 방법을 알린다.
- 테스트를 실행하지 못했으면 "테스트를 실행하지 못했습니다"라고 이유와 함께 분명히 적는다.
- 사용자가 "듣고 있다가 고쳐 달라고 하면 고쳐 줘"라고 하면, 고쳐 달라고 할 때까지 피드백을 번호 목록으로 기록만 한다.

## 프로젝트 개요
- 만 3~5세 유아용 아이패드 놀이 웹앱이다. 놀이는 요리 놀이, 한글 놀이터, 숫자 놀이, 색칠 놀이, 생각 놀이터(만 4~5세), 아이스크림 가게(만 4~5세), 손 씻기, 양치질하기 여덟 가지다.
- 접속 주소: https://kcw1403.github.io/cooking-game/ (GitHub Pages, `main` 브랜치 루트 배포)
- 자세한 소개는 `README.md`, 개발 과정·피드백·QA·남은 할 일은 `docs/개발기록.md`에 있다. **작업을 이어서 시작할 때는 `docs/개발기록.md`의 "남은 할 일"부터 확인한다.**

## 파일 구성
| 파일 | 내용 |
|---|---|
| `index.html` | 놀이 선택 화면 (동물 마을: 놀이마다 가게 하나). 동물 그림(`ANIMAL`)은 `icecream.html`에서 복사한 것 |
| `cooking.html` | 요리 놀이 7종 (`RECIPES` 객체에 요리별 단계 정의). 마지막 단계에 오는 동물 손님 그림(`ANIMAL` 안의 `CHAR`, `guestSVG`)은 `icecream.html`에서 복사한 것이라, 한쪽을 고치면 다른 쪽도 함께 고친다 |
| `hangul.html` | 한글 놀이터 (아기 모드 / 언니·형 모드). 별 5개(언니·형 모드 10개)를 모으면 마무리 화면과 스티커(`roundOver`, `giveSticker`). 이 코드는 `numbers.html`과 똑같으니 함께 고친다. 동물 친구 그림(`ANIMAL`)은 `icecream.html`에서 복사한 것 |
| `numbers.html` | 숫자 놀이터 (1~5 / 1~10). 별 5개(1~10은 10개)마다 마무리 화면과 스티커. 배경에 셀 수 있는 것을 넣지 않는다. 동물 친구 그림(`ANIMAL`)은 `icecream.html`에서 복사한 것 |
| `coloring.html` | 색칠 놀이. 배경은 크레용 동산, 모자 쓴 곰·고양이(`ANIMAL`)는 `icecream.html`에서 복사한 것. (24색 크레용으로 문질러 칠하기. 모드 없음. 어디서 시작하든 칠해짐. 선을 조금 넘으면 칸 안에만 칠하고(`SNAP`), 많이 넘으면 그대로 칠함. 색이 바뀌는 크레용·무지개 크레용(`PENS`), 지우개, 최근 30획 되돌리기. 넓게 닿은 손바닥은 무시(`PALM`). 내 그림책은 IndexedDB `color-book`에 100장까지). 그림 144장(18개 카테고리 × 8장, 한 장에 5칸 이상)은 `PICS` 배열(칸 `regions`, 눈·입 `details`, 카테고리 `cat`), 카테고리는 `CATS`, 색은 `COLORS`(24색, 누르면 바로 골라짐), 붓 굵기는 `SIZES`(5단계) |
| `think.html` | 생각 놀이터. 배경은 장난감 놀이방, 동물 친구 그림(`ANIMAL`)은 `icecream.html`에서 복사한 것. (규칙 찾기, 그림자 짝 찾기, 카드 짝 맞추기, 가게 놀이, 분류하기). 난이도는 `mode`(easy/hard)와 자동 단계 `sub()`, 단계별 설정은 `PLEVEL`·`SLEVEL`·`GLEVEL`·`CLEVEL`. 카드 짝은 단계 없이 늘 4×4이고 처음에 3초(`PEEK`) 보여 준다. 그림자 그림 24장은 `coloring.html`의 `PICS`를 복사한 것이라, 원본 그림을 고치면 여기도 함께 고친다 |
| `icecream.html` | 아이스크림 가게. 물건은 `FLAVORS`·`TOPS`·`BASES`·`DECOS`(`price` 0은 처음부터 있음), 난이도는 `LEVEL`, 아이스크림 그림은 `iceSVG`, 손님은 `CHAR`·`guestSVG`, 오늘의 날은 `THEMES`·`sceneSVG`, 톡톡 뿌리는 것은 `POUR`. 물건을 늘리면 이름이 들어간 음성 문장도 새로 만든다 |
| `handwash.html` | 손 씻기. 동물 친구 20명 가운데 골라 수도꼭지 → 비누 → 손바닥·손등·손가락 사이·엄지·손톱 → 헹구기 → 잠그기 → 닦기. 순서는 `STEPS`, 손 그림은 `handSVG`, 씻은 친구는 하루 동안만 깨끗함(`wash-clean`). 동물 그림은 `icecream.html`에서 복사한 것 |
| `toothbrush.html` | 양치질하기. `handwash.html`과 같은 짜임(친구 고르기, `STEPS`, 세균 문지르기, `teeth-clean`). 이가 없는 새와 개구리는 뺀 16명. 입 그림은 앞에서 본 `frontSVG`와 위에서 본 `archSVG` |
| `index_v1_sandwich.html` | 첫 버전 보관용, 수정하지 않음 |
| `img/fluent/` | 요리 놀이 3D 그림 (Fluent Emoji 3D PNG, 파일 이름은 이모지 코드). `LICENSE`를 지우지 않는다 |
| `tools/make-voice.ps1` | 예전에 쓴 음성 mp3 만들기 (Azure TTS, 지금은 쓰지 않음). 키는 사용자 환경 변수 `AZURE_SPEECH_KEY`, `AZURE_SPEECH_REGION`에서 읽는다 |
| `tools/make-voice-melo.py` | 음성 mp3 만들기 (MeloTTS 한국어, 무료). 새 문장은 이 도구로 만든다. 아직 mp3가 없는 문장만 만들고, 아홉 화면의 `voice/list.js?v=` 버전도 바꾼다. 만든 뒤에는 발음을 꼭 확인한다 (문장 첫 낱말과 "~기"가 흐려질 때가 있음) |
| `voice/list.js` | 음성 mp3 목록 (`VOICE_FILES`: mp3 이름 → 문장). mp3도 `voice/`에 둔다 |
| `sw.js`, `manifest.webmanifest`, `public/icons/` | 인터넷 없이 놀기와 홈 화면 아이콘. `settings.html`에서 받기를 마친 기기에서만 켜진다(`localStorage`의 `offline`이 `on`). 새 화면이나 그림을 추가하면 `sw.js`의 `PAGES`·`FILES`에도 적는다. 각 화면 끝의 "인터넷 없이도 놀기" 코드는 `settings.html`까지 여덟 파일에 똑같이 둔다 |
| `settings.html` | 설정 화면(어른용, 음성 없음). 인터넷 없이 하기 받기·지우기 |
| `tools/make-icons.js` | 홈 화면 아이콘 만들기 (Playwright 필요) |
| `tools/voice-lines.html` | 개발용 도구. 아홉 화면의 `voiceLines()`를 모아 음성 문장표를 만든다 |
| `lang/lang.js`, `lang/zh.js`, `voice/zh/` | 중국어(간체자) 버전. 놀이 코드는 한국어로만 쓰고, 중국어를 고른 기기에서는 `lang.js`가 화면 글과 말을 `zh.js` 번역표로 바꾼다. 한글 놀이터는 중국어에 없다. **새 글이나 문장을 넣으면 `zh.js`에도 번역을 넣고** `tools/lang-check.html?lang=zh`로 `docs/음성문장-중국어.txt`를 다시 만든 뒤 `tools/make-voice-melo.py --zh`로 음성을 만든다 |
| `tools/lang-check.html` | 개발용 도구. 중국어 문장표를 만들고 번역이 빠진 문장을 찾는다 |
| `docs/음성문장.txt` | 음성 문장표 (mp3 이름, 문장, 쓰는 놀이). `tools/voice-lines.html` 결과를 저장한 것 |
| `assets/raw/`, `public/assets/` | 이미지 AI로 만든 그림의 원본과 게임용 그림. `scripts/process-assets.js`(`npm run assets`)가 누끼·크기·압축을 하고, `public/assets/toddler-assets.js`가 화면에 연결한다. 규칙은 스킬 `toddler-game-assets`. `package.json`은 이 도구용이고 놀이 화면은 쓰지 않는다 |
| `coloring-src/` | 색칠 그림 개발 자료. 앱은 쓰지 않음. `custom/`(원본 선 그림 이미지), `pics/`(그림별 현재 모습 png와 PICS 코드 txt), `contact-sheet.png`(144장 목록), `index.csv`, `rules.md`(그림 규칙 발췌) |
| `coloring-src/tools/` | 선 그림 이미지를 `PICS` 항목으로 바꾸는 Python 스크립트(`trace.py`, `config.py`, `apply.py`, `gen.py`). 쓰는 방법은 `coloring-src/tools/README.md` |

## 코드 규칙
- 각 놀이는 HTML 파일 하나에 CSS·JS를 모두 넣는다. 외부 라이브러리, 이미지, 소리 파일을 쓰지 않는다. 그림은 이모지, CSS, SVG로 그린다. 예외: 음성 mp3와 그 목록(`voice/`), 요리 놀이 3D 그림(`img/fluent/`), 이미지 AI로 만든 그림(`public/assets/`)만 따로 둔다.
- 요리 놀이(`cooking.html`)는 화면에 들어온 이모지 글자를 `img/fluent/<코드>.png`(Microsoft Fluent Emoji 3D, MIT)로 자동으로 바꾼다. 새 이모지를 쓰면 같은 저장소의 3D PNG를 `img/fluent/`에 넣고 `FLUENT` 목록에 코드를 추가한다. 그림이 없는 이모지는 글자 그대로 보인다.
- 그림을 SVG·CSS·canvas로 직접 그릴 때는 프로젝트 스킬 `svg-3d-style`(`.claude/skills/svg-3d-style/SKILL.md`)의 3D 그림체 규칙을 따른다.
- 다크 모드에서도 밝은 색 그대로 보이게, 모든 화면에 `<meta name="color-scheme" content="only light">`와 `:root { color-scheme: only light; }`("화면 고정" CSS 블록 안)를 둔다. 새 화면에도 넣는다.
- 크기는 `--u: min(1vw, 1vh)` 단위로 정해 가로·세로 화면 모두에 맞춘다.
- 터치는 Pointer Events를 쓰고, iOS 확대·스크롤·길게 누르기 메뉴를 막는다. 막는 코드는 "화면 고정" CSS·JS 블록으로 아홉 화면에 똑같이 들어 있다(두 손가락 확대, 두 번 눌러 확대, 화면 끌기·튕김, 길게 누르기 메뉴, Ctrl+휠). 한 손가락 끌기는 실제로 스크롤할 내용이 있는 `overflow-y: auto` 목록 안에서만 허용한다. 새 화면을 만들면 이 블록을 그대로 넣는다.
- 요리 놀이의 각 단계는 `hintFn`으로 다음에 할 동작(tap / hold / rub / drag)을 알려 줘야 한다. 힌트 손가락과 자동 테스트가 이 값을 쓴다.
- 음성은 `speak()`(요리 놀이는 `say()`)로만 읽는다. `speak()`는 `VOICE.play()`를 거쳐, `voice/list.js`에 있는 문장은 `voice/<문장 해시>.mp3`를 재생한다. **기기 음성(Web Speech API)은 쓰지 않는다.** mp3가 없는 문장은 소리가 나지 않으므로, 새 문장은 MeloTTS(`tools/make-voice-melo.py`)로 꼭 mp3를 만든다. 소리 크기는 `VOICE`의 `gainOf()`가 재생할 때 같게 맞춘다. 문장 배열을 주면 조각을 이어서 읽는다 (예: `speak([낱말 + '!', 칭찬])`).
- `VOICE` 코드는 `index.html`, `cooking.html`, `hangul.html`, `numbers.html`, `coloring.html`, `think.html`, `icecream.html`, `handwash.html`, `toothbrush.html`에 똑같이 들어 있다. 고칠 때는 아홉 파일을 함께 고친다.
- 읽는 문장을 새로 넣거나 바꾸면 그 파일의 `voiceLines()`에도 반영하고, `tools/voice-lines.html`로 `docs/음성문장.txt`를 다시 만든다. 숫자·낱말·칭찬을 이어 붙이는 문장은 한 문장으로 합치지 말고 배열로 나눠서 문장 수를 줄인다.
- mp3로 바꾸는 작업 진행 상황은 `docs/개발기록.md` 5장에 있다.
- 코드 주석과 문서는 한국어로 쓴다.

## 테스트
1. 저장소 폴더에서 로컬 웹서버를 띄운다: `python -m http.server 8000` (아이패드로 확인할 때는 `--bind 0.0.0.0`)
2. 브라우저를 아이패드 크기(가로 1024×768, 세로 768×1024)로 맞춰 바뀐 화면을 직접 확인한다.
3. 요리 놀이를 고쳤으면, 각 단계의 `hintFn` 결과대로 터치·끌기·문지르기를 흉내 내는 자동 플레이로 7종 모두 처음부터 끝까지 통과하는지 확인한다. 브라우저 창이 가려져 있으면 애니메이션이 멈추므로, 자동 테스트 때는 애니메이션을 끄고 실행한다.
4. 브라우저 콘솔 오류가 없는지 확인한다.
   - 음성을 고쳤으면, 놀이를 진행한 뒤 `VOICE.heard`(실제로 읽은 문장)가 모두 `voiceLines()`에 들어 있는지 확인한다.
5. 테스트가 끝나면 로컬 웹서버를 끈다.

## 커밋·배포
- 커밋 작성자는 이 저장소에만 설정한다: `user.name "kcw1403"`, `user.email "kcw1403@users.noreply.github.com"`
- 커밋 메시지는 한국어로, 바꾼 내용을 구체적으로 쓴다.
- push하면 GitHub Actions의 Pages 배포가 1~2분 걸린다. 배포 성공과 배포된 파일 내용까지 확인한다. 아이패드에서는 캐시 때문에 최대 10분 정도 예전 화면이 보일 수 있다.
- 여러 PC에서 작업하므로, 시작할 때 `git pull`, 마칠 때 커밋하고 push한다.
- 의미 있는 변경을 하면 `docs/개발기록.md`의 진행 순서, 피드백 반영, 남은 할 일도 함께 고친다.
