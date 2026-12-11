# PROJECT_MAP

이 저장소에 어떤 파일이 있는지 적는 지도입니다. computer theory 저장소와 같은 구성이라, 그쪽과 다른 점을 함께 적습니다.

## 파일 목록

| 파일 | 설명 |
|---|---|
| index.html | 첫 화면(GitHub Pages). 레트로 창 + 맨 위 묶음 탭 5개 + 단원 상자마다 주제 목록(번호 · 주제 · 별 다섯 개, 창이 넓으면 두 단) + 왼쪽 고정 목차. computer theory 와 달리 세부내용 열과 줄마다의 준비 중 꼬리표가 없고(단원 머리에 `노트 0 / 14`), 키워드 대신 중요도 별(★5 는 이름에 형광펜), 단원 상자에 설명 한 줄이 있음. 토익 포인트는 첫 화면에 없고 단원 노트의 주제 머리에만 있음. `npm run index` 로 만듦 |
| basic/·verb/·verbal/·link/·special/ `단원번호/index.html` | 단원 노트 16장(예: `verb/4/`). 단원 머리 + 주제마다 `<article id="n-4-1">`(번호·이름 띠, 중요도·토익 포인트, 공부 칸)이 쭉 이어짐 + 이전·목차·다음 단원. 그림은 단원 폴더 `4-1-fig-1.png` 처럼 주제 번호를 붙임. computer theory 와 달리 번호가 `묶음.단원.주제`가 아니라 `단원.주제` |
| assets/sidebar.css · assets/sidebar.js | 왼쪽 고정 목차. 첫 화면과 단원 노트가 같은 파일을 불러 씀(`data-root`, 노트는 `data-current`=단원번호). 묶음 › 단원 드롭다운, 좁은 화면은 서랍 |
| assets/toc.js | 왼쪽 목차 데이터. `scripts/gen_index.py` 가 index.html 과 함께 만듦, 손으로 고치지 않음 |
| assets/note.css | 단원 노트 16장이 같이 쓰는 모양. computer theory 와 달리 묶음 색을 여기 적지 않고 노트 `body` 의 style 에서 받음(탭이 다섯이라 노트 제목줄 탭은 좁으면 줄바꿈) |
| scripts/index-data.json | 목차 원본 데이터(묶음 id·이름·색, 단원 번호·이름·설명, 주제 이름·중요도·LC·토익 포인트). "토익 대비 중학 영문법 학습 순서" 목차에서 옮김 |
| scripts/gen_index.py | 첫 화면 만들기(`npm run index`). 칸이 채워진 주제는 단원 노트의 그 자리로 자동 링크 |
| scripts/make_notes.py | 단원 노트 빈 페이지와 Word 원고 만들기(`npm run notes`). gen_index.py 와 달리 없는 파일만 새로 만들고 있는 파일은 건드리지 않음. computer theory 에는 없던 파일 |
| scripts/note_sync.py | 단원 Word 원고 → 단원 노트의 주제별 공부 칸 반영(목록 단계·굵게·고친 곳 표시·Word 수식·그림·표). make_notes.py 와 달리 이미 있는 노트의 칸만 바꿈 |
| 노트 원고/ (git 제외) | 단원 16개의 Word 원고(`동사/4 시제.docx` …, 안에 주제가 쭉 이어짐). 고친 뒤 "4 노트 반영해줘" |
| scripts/serve.mjs | 미리보기 서버(8091) + `/__feedback`. computer theory(8090)와 달리 노트 폴더 목록을 index-data.json 에서 읽음 |
| scripts/memo.mjs | `npm run memo` — 서버 켜고 `?memo=1`로 열기 |
| tools/memo.js | 피드백 모드 화면 쪽(`?memo=1`). 위치를 "묶음 › 단원 › 주제"로 적음 |
| docs/feedback-mode.md | 피드백 모드 켜기·쓰는 법·기록 형식·처리 순서 |
| .github/workflows/pages.yml | main 에 push 하면 index.html·fonts·tools/memo.js·assets·노트 폴더만 Pages 에 배포(빌드 없이 복사) |
| fonts/ | 쿠키런 400·700·900, 메이플스토리 300·700, 넥슨 Lv2 고딕 서브셋, KoPub World 돋움 Medium 서브셋 (computer theory 에서 복사) |
| .design/style-lock.md | 확정한 색·글꼴·배치 값 (computer theory 것을 옮기고 다른 점만 더함) |
| .impeccable/config.json | 디자인 점검 훅이 일부러 둔 모양(굵은 테두리+둥근 모서리, 창 속 상자)을 다시 지적하지 않게 하는 예외 목록 |
| package.json | `npm run serve`, `memo`, `index`, `notes` (외부 패키지 없음) |
| README.md | 저장소 소개 + 노트 쓰는 방법 |
| CLAUDE.md | Karpathy 코딩 가이드라인 + 프로젝트 규칙(한글 커밋, 목차, 피드백 모드, 노트 원고) |
| .gitignore | 키·비밀번호·토큰 파일, 운영체제·편집기·Python·Node 부산물, 피드백 기록, 노트 원고 제외 |
| PROJECT_MAP.md | 이 지도 문서 |
