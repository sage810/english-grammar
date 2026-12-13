<!-- 출처: https://github.com/multica-ai/andrej-karpathy-skills (CLAUDE.md) -->

# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

---

## 프로젝트 규칙

### 이력관리 (git)

- 커밋 메시지는 **한글**로 작성한다.
- 형식: 첫 줄에 `요약: 핵심 내용`을 쓰고, 필요하면 한 줄 띄운 뒤 상세 설명을 쓴다.
  - 예: `CLAUDE.md 추가: Karpathy 코딩 가이드라인 적용`

---

## 프로젝트 규칙

computer theory(https://github.com/sage810/computer-theory)와 같은 구성의 사이트다. 디자인·스크립트·원고 방식을 그쪽에서 옮겼고 내용만 영문법이다.
용어: **묶음**(맨 위 탭 5개) › **단원**(1~16, 단원마다 노트 한 페이지) › **주제**(`단원.순번`, 예: 4.1).

### napkin (저장소 요령 모음)

- 세션을 시작하면 `.claude/napkin.md`(이 저장소에서 반복된 실수·요령)를 읽고 따른다 — napkin 스킬(`.claude/skills/napkin/`, info class 에서 원본 그대로 가져옴, github.com/blader/napkin, MIT). 새로 배운 요령은 거기에 정리한다.

### 이력관리 (git)

- 커밋 메시지는 **한글**로 작성한다.
- 형식: 첫 줄에 `요약: 핵심 내용`을 쓰고, 필요하면 한 줄 띄운 뒤 상세 설명을 쓴다.
- push 하면 GitHub Pages(https://sage810.github.io/english-grammar/)에 자동으로 올라간다. push 는 요청할 때만.

### 목차 (첫 화면)

- 목차 원본 데이터는 `scripts/index-data.json` (묶음 id·색, 단원 번호·이름·설명, 주제 이름·중요도 `star`·듣기 `lc`·토익 포인트 `d`).
- `index.html` 과 `assets/toc.js` 는 생성물이다. 손으로 고치지 않고 `npm run index` 로 다시 만든다.
- 단원을 새로 넣었으면 `npm run notes` 로 빈 단원 노트와 Word 원고를 만든다(이미 있는 파일은 건드리지 않음). 묶음을 새로 넣었으면 `.github/workflows/pages.yml` 의 복사 목록에도 그 id 를 넣는다.

### 피드백 모드 (수정 요청 메모)

- **"피드백 모드"** 또는 **"메모 켜줘"** → `npm run memo` 를 실행해 켠다. 묶음을 말하면 `npm run memo -- basic|verb|verbal|link|special`, 단원 번호를 말하면 `npm run memo -- 4`(그 단원 노트), 주제 번호면 `npm run memo -- 4-1`(단원 노트의 그 자리).
  끝나면 열린 주소 한 줄과 쓰는 법(글 드래그 또는 🎯 요소 고르기 → 📝 메모 → 요청 적기 → 📤 보내기 → "피드백 처리해줘")을 알린다.
- **"피드백 처리해줘"** → `.claude/feedback.md` 의 `[ ]` 항목을 `docs/feedback-mode.md` 4절 순서대로 처리한다(최소 diff, 끝나면 `[x]` + 한 줄).
- **세션 시작 때 `.claude/feedback.md` 에 `[ ]` 항목이 있으면 먼저 알린다.**
- 붙여넣은 `[수정 요청]` 글(GitHub Pages 에서 복사한 것)도 같은 순서로 처리한다.
- "메모 꺼줘" → 주소 끝을 `?memo=0` 으로 열게 안내한다(서버는 끌 필요 없다).
- 설명서: `docs/feedback-mode.md`

### 노트 원고 (Word → 노트 반영)

- 노트는 **단원마다 한 페이지**(`verb/4/index.html`, 안에 4.1~4.7 이 쭉 이어짐, 주제 자리는 `#n-4-1`).
- 단원마다 Word 원고가 `노트 원고/<묶음 이름>/<단원번호> <단원 이름>.docx` 에 있다(예: `노트 원고/동사/4 시제.docx`). 안에 주제가 쭉 이어진다. **git 에 올리지 않는다**(Word 작성자 이름이 들어감, `.gitignore`).
- 원고 서식: 제목(`번호 이름`, 예: `4.1 현재진행형`) → 위치 줄(· 중요도 · └ 토익 포인트) → **제목 1 = 칸 이름**(보통 주제 이름) → 글머리 목록 하나(첫 단계 굵게 = 묶음, 그 아래 `**용어** : 설명`, 더 아래 설명·예문) · 그림 · 표. 빈 원고는 글머리 한 줄 "아직 비어 있어요." 칸을 더 만들려면 제목 1 을 하나 더 쓴다.
- 원고 번호 단계 규칙: **`1.` › `(1)` › `①`** 순서로 쓴다. 노트에서는 `1.` 은 그대로, `(1)` 은 한 단계, `①` 은 두 단계 들여쓰고(`<div class="in1">`·`in2`), 그 아래 글·표·목록은 다음 번호가 나올 때까지 같은 단계에 둔다(`note_sync.py` 의 `outline_depth`).
  글머리표 대신 직접 친 `-` 로 시작하는 줄은 글머리표 항목이 되고, 그 바로 아래 들여쓴 줄(Tab 포함)은 그 항목에 줄바꿈으로 붙는다.
  문단 안에서 줄 바꿈(Shift+Enter) 뒤에 번호가 오면 거기서 문단을 나눠 번호 단계대로 들여쓴다.
- 형광펜: 원고의 **밑줄**은 그 묶음 색 형광펜(`<mark>`), **Word 형광펜**은 어느 묶음에서나 같은 다섯 색 — 노랑 `#fdeeb5`(`mark.hy`) · 분홍(Word 의 자홍·빨강) `#fbd9e7`(`mark.hp`) · 민트(Word 의 연두·청록) `#cdeee0`(`mark.hm`) · 보라(Word 의 자주) `#e2d7f8`(`mark.hv`) · 하늘(Word 의 파랑·옥색) `#cde4f8`(`mark.hs`).
  Word 형광펜에는 색을 추가할 수 없어서, 원고 16개에 같은 다섯 색의 **글자 스타일 `형광 노랑·분홍·민트·보라·하늘`**(스타일 id `HlYellow`·`HlPink`·`HlMint`·`HlViolet`·`HlSky`, 글자 음영)을 넣어 두었다 — 글을 고르고 홈 탭 스타일 목록에서 누르면 Word 에서도 그 색으로 보이고 노트에 같은 색으로 반영된다(`note_sync.py` 가 스타일·글자 음영의 색값으로 알아봄). `npm run notes` 로 새로 만드는 원고에는 이 스타일이 없으니 필요하면 다시 넣는다.
- 모든 원고 맨 뒤에는 `※ 번호 매기는 방식` 안내(1. › (1) › ①, 연보라 글씨)가 있다. 이 줄부터는 노트에 반영하지 않는다(`note_sync.py` 의 `NUM_NOTE`). 내용은 그 줄 위에 쓴다. `npm run notes` 로 새로 만드는 원고에는 없으니 필요하면 넣는다.
- **들여쓰기는 언제나 살린다**(사용자 지시): 원고 줄 맨 앞의 공백·Tab(문단 맨 앞, 표 칸 안 각 줄 맨 앞)은 노트에서 `&nbsp;` 빈칸으로 그대로 보이게 한다.
  표 칸 안에서 들여쓰기 없이 `(1)` 로 시작하는 줄은 4칸, `①` 은 8칸 자동으로 들여쓴다.
- **예문은 앞으로도 언제나 이렇게**(사용자 지시): `[예문]` 한 줄짜리 문단 → 노트에서 누르면 접고 펴는 버튼(처음엔 접힘, 문장 수 표시, `<details class="ex">`). 바로 아래 보통 문단들을 다음 표·목록·번호·`[예문]` 전까지 담는다. 영어 문장 바로 다음 한국어 해석 줄은 간격을 5px 로 붙인다.
- 사용자가 Word 를 고치고 **"4 노트 반영해줘"**("4-1 노트 반영해줘"면 그 주제가 든 단원 원고)라고 하면:
  1. `python -I scripts/note_sync.py "노트 원고/<묶음 이름>/<단원번호> ….docx" <묶음 id>/<단원번호>` 로 반영한다(예: `… "노트 원고/동사/4 시제.docx" verb/4`). 원고에 있는 주제마다 공부 칸만 바뀌고(머리·이전/다음 그대로), 그림은 단원 폴더 `4-1-fig-1.png …`, 분홍(`A3356B`) `[원본과 다름 …]` → `<span class="fix">`, 굵게 → `<strong>`, 밑줄 → `<mark>`(묶음 색 형광펜). 파일이 Word 에 열려 있어 읽기가 막히면 사본을 만들어 읽거나 닫아 달라고 한다.
  2. 그림 설명(alt)은 원고의 "대체 텍스트"를 쓰고, 없으면 그림을 보고 직접 적는다(기본값 "그림" 그대로 두지 않는다).
  3. 원고 제목이 노트 제목과 다르면 스크립트가 알린다 → 목차 이름도 바꿀지 사용자에게 묻고, 바꾸면 `scripts/index-data.json`·단원 노트의 주제 머리를 함께 고친다.
  4. `npm run index` 로 첫 화면을 다시 만든다(칸이 하나라도 채워진 주제는 단원 노트의 그 자리로 자동 링크, 그런 단원은 단원 이름도 링크, "연결된 자료" 숫자와 왼쪽 목차 데이터 `assets/toc.js` 갱신). 미리보기(8091)로 확인하고 커밋. push 는 요청할 때만.
- 노트(HTML)를 직접 고친 경우 Word 원고와 어긋나므로, 고친 뒤 Word 도 맞춰 둘지 사용자에게 묻는다.
