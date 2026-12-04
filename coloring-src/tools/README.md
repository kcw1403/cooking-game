# 색칠 그림 변환 도구

`coloring-src/custom/`의 선 그림 이미지를 `coloring.html`의 `PICS` 항목(칸 `regions`, 선 `details`)으로 바꾸는 개발용 스크립트입니다. 앱은 이 폴더를 쓰지 않습니다.

## 준비

- Python 3.10 이상
- 패키지: `pip install opencv-python numpy scipy scikit-image pillow`
- `gen.py`는 Chrome 또는 Edge가 설치되어 있어야 합니다(헤드리스로 화면을 찍음). Windows 기준 경로를 찾습니다.

## 파일

| 파일 | 내용 |
|---|---|
| `trace.py` | 이미지의 선을 따서 칸과 선으로 바꿈. `survey`는 칸 번호 지도, `build`는 PICS 항목(`out/<id>.txt`)과 미리보기(`out/prev_<id>.png`)를 만듦 |
| `config.py` | 그림별 설정. `META`(id, 이름, 카테고리), `CFG`(칸 합치기 `merge`, 고를 칸 `keep`, 지울 곳 `erase`, 덧그릴 선 `line` 등), 칸 이름 `names` |
| `apply.py` | `out/<id>.txt`를 `coloring.html`의 해당 PICS 항목에 넣음 |
| `gen.py` | 현재 `coloring.html`로 `contact-sheet.png`, `pics/<카테고리>/<id>.png`·`.txt`, `index.csv`를 다시 만듦 |
| `out/` | 중간 결과. 저장소에 올리지 않음(`.gitignore`) |

## 새 그림을 넣는 순서

1. 이미지를 `coloring-src/custom/<id>.png`(또는 `.jpg`)로 넣습니다. `<id>`는 `coloring.html`의 그림 id와 같아야 합니다.
2. `config.py`의 `META`에 `'<id>': dict(name='이름', cat='카테고리')`를 추가합니다.
3. `python trace.py survey <id>` 로 `out/survey_<id>.png`(칸 번호 지도)를 만들어 봅니다.
4. 칸이 11개를 넘거나 작은 칸이 있으면 `config.py`의 `CFG['<id>']`에 `merge=[(합칠 칸, 받을 칸), ...]`를 적습니다. 넓이 150 미만인 칸은 자동으로 옆 칸에 합쳐집니다.
5. `python trace.py build <id>` 로 변환하고 `out/prev_<id>.png`로 모양을 확인합니다.
6. `python apply.py <id>` 로 `coloring.html`에 넣습니다.
7. 저장소 폴더에서 로컬 웹서버를 띄워 앱에서 칸 칠하기와 콘솔 오류를 확인합니다.
8. `python gen.py sheet`, `python gen.py pics <id>`, `python gen.py csv` 로 목록 자료를 갱신합니다.

Windows 콘솔에서 한글이 깨지면 `set PYTHONIOENCODING=utf-8`(PowerShell은 `$env:PYTHONIOENCODING = 'utf-8'`)을 먼저 실행합니다.
