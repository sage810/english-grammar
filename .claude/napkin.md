# Napkin Runbook

## Curation Rules
- Re-prioritize on every read.
- Keep recurring, high-value notes only.
- Max 10 items per category.
- Each item includes date + "Do instead".

## Execution & Validation (Highest Priority)
1. **[2026-12-13] 단원 노트의 공부 칸은 `note_sync.py` 가 원고로 통째로 다시 씀 — HTML 을 손으로 고치면 다음 반영에 사라짐**
   Do instead: 모양은 `assets/note.css` 에 칸 id 선택자(`#s-8-2-1 table:nth-of-type(2) td`)로, 원고 서식 → HTML 규칙은 `scripts/note_sync.py` 에 넣고 `python -I scripts/note_sync.py "<원고>" <묶음>/<단원>` 으로 다시 반영.
2. **[2026-12-13] 고친 화면 확인 — Playwright 없이도 됨**
   Do instead: `npm run serve`(8091) 를 켜 두고 `msedge --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=3000 --window-size=1100,1500 --screenshot=<scratchpad>\x.png "http://127.0.0.1:8091/<묶음>/<단원>/index.html?memo=0#n-8-2"` → Read 로 본다.
   폰 폭은 `--window-size=390` 을 쓰지 말 것 — 헤드리스 Edge 는 창을 최소 504px 로 그리고 잘라서 "오른쪽이 잘린" 가짜 화면이 나온다. `assets/_phone.html` 에 `<iframe src="../index.html?memo=0" width="375">` 를 두고 찍은 뒤 지운다.
3. **[2026-12-13] `serve.mjs` 는 `index.html`·`fonts/`·`tools/`·`assets/`·묶음 폴더만 내줌 — 저장소 맨 위에 둔 임시 페이지는 404**
   Do instead: 비교·클릭 시험용 임시 페이지는 `verbal/8/_t.html` 처럼 그 폴더 안에 두고(누름 시험은 `</body>` 앞에 `<script>…click()</script>`), 캡처 뒤 바로 지운다.
4. **[2026-12-13] 표 순서로 가리키는 CSS(`table:first-of-type`)는 원고에서 표 순서가 바뀌면 엉뚱한 표에 붙음**
   Do instead: 원고를 다시 반영한 뒤 그 칸의 표 개수·순서를 확인하고 캡처로 글꼴을 눈 확인.

## Shell & Command Reliability
1. **[2026-12-13] Edge `--screenshot=` 경로의 파일 이름에 한글이 있으면 아무 파일도 안 생김**
   Do instead: 캡처 파일 이름은 영문(`cookierun-400.png`), 경로는 Windows 형식(`C:\…\scratchpad\x.png`).
2. **[2026-12-13] Python 출력이 콘솔(cp949)에서 깨지거나 멈춤**
   Do instead: `PYTHONIOENCODING=utf-8 python -I …`, 한글 결과는 파일로 써서 읽거나 `git diff` 로 본다.
3. **[2026-12-13] 원고가 Word 에 열려 있음(`~$8 동명사.docx` 잠금 파일)**
   Do instead: 원고를 scratchpad 에 `8.docx` 로 복사해 `note_sync.py` 에 그 경로를 넘긴다 — 결과는 같고 Word 를 닫아 달라고 할 필요 없다.
4. **[2026-12-13] 여러 줄 문자열 치환(assert count==1)이 `f'…\n…'` 같은 리터럴 백슬래시 때문에 안 맞음**
   Do instead: 작은 단위로 나눠 치환하고 백슬래시는 `chr(92)` 로 이어 붙인다. 작은 수정은 Edit 도구.
5. **[2026-12-15] Git Bash 에서 `git show origin/main:.gitignore` 가 `origin\main;.gitignore` 로 바뀌어 실패(경로 자동 변환)**
   Do instead: 명령 앞에 `MSYS_NO_PATHCONV=1` 을 붙인다.
6. **[2026-12-15] 저장소 파일은 CRLF 로 들어 있음 — `.gitattributes` 에 `* text=auto` 를 넣으면 모든 파일이 바뀐 것으로 잡힐 수 있음**
   Do instead: `.gitattributes` 를 만들지 않는다. 고친 파일은 `file <파일>` 로 CRLF 가 그대로인지 확인.

## Domain Behavior Guardrails
1. **[2026-12-13] Word 원고 서식 → 노트: 굵게 `<strong>` · 밑줄 `<mark>`(묶음 색 형광펜) · 분홍 `A3356B` → `<span class="fix">`**
   Do instead: 표에서 밑줄 글자 줄 + 바로 아래 영어 줄은 개수가 같으면 짝맞춤(`.gloss`, 영어는 처음엔 보임·누르면 가림, 표 아래 모두 가리기/보이기). 영어는 띄어쓰기로 나누고 "decide, decline" 처럼 쉼표로 이은 건 한 덩어리(개수가 안 맞으면 쉼표로 나눔). 밑줄은 한글 한 글자 = 한 짝(레인디어 → 4짝, 딘2 → 1짝).
2. **[2026-12-13] 예문 모양은 사용자가 확정함 — 모든 단원에 같게**
   Do instead: 원고의 `[예문]` 문단 → 접힌 버튼(`details.ex`, 문장 수), 영어 줄 바로 다음 한국어 해석은 5px 로 붙임(`p.en`/`p.ko`). `note_sync.py` 의 `example_block` 이 자동 처리하니 손으로 HTML 을 만들지 말 것.
3. **[2026-12-13] 원고 파일·제목에 글자를 바꿔 넣을 때(예: 동명사 → 동명사(~ing))**
   Do instead: `word/document.xml` 에서 글자가 한 run 안에 있는지 먼저 확인하고 zip 을 다시 써서 고친다. 파일 이름은 그대로 둔다(노트 반영 명령이 그 이름을 씀).

## User Directives
1. **[2026-12-13] 글꼴·색 같은 디자인 선택은 후보를 실제 화면에 입혀 캡처로 보여 주고 고르게 한다**
   Do instead: 후보마다 이름·색값·쓰인 곳을 붙여 한 장 비교 캡처 + 낱장 캡처 → 추천 1개와 함께 묻는다.
