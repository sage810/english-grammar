# english grammar

토익 대비 중학 영문법 공부 노트를 모아 두는 저장소입니다.

- 사이트: https://sage810.github.io/english-grammar/
- 첫 화면: `index.html` (묶음 탭 5개 → 단원 16개 → 주제 103개 → 중요도 · 토익 포인트)
- 묶음별 주소: `#basic` 품사와 문장(1~3단원), `#verb` 동사(4~6), `#verbal` 준동사(7~10), `#link` 비교·전치사·접속사·관계사(11~14), `#special` 가정법·특수 구문(15~16)
- 단원 노트: `basic/1/`, `verb/4/`, `link/13/` … 단원마다 `index.html` 한 장 (16장). 안에 그 단원 주제가 쭉 이어지고 자리는 `#n-4-1`. 모양은 `assets/note.css` 하나로 같이 바뀜
- 디자인과 구성은 [computer-theory](https://github.com/sage810/computer-theory) 와 같습니다.

## 노트 쓰기와 목차 연결

1. 단원마다 Word 원고가 `노트 원고/<묶음 이름>/<단원번호> <단원 이름>.docx` 에 있습니다(예: `노트 원고/동사/4 시제.docx`, 이 PC·OneDrive 에만, GitHub 에는 올리지 않음).
2. Word 를 고친 뒤 Claude 에게 "4 노트 반영해줘"라고 하면 `scripts/note_sync.py` 로 단원 노트(`verb/4/index.html` 등)를 고칩니다.
3. `npm run index` 로 첫 화면을 다시 만들면, 칸이 하나라도 채워진 주제는 목차에서 자동으로 링크되고 "연결된 자료" 숫자와 왼쪽 고정 목차(`assets/toc.js`)도 맞춰집니다. 목차 원본 데이터는 `scripts/index-data.json` 입니다.

## 명령

| 명령 | 하는 일 |
|---|---|
| `npm run serve` | 미리보기 서버 (http://127.0.0.1:8091/) |
| `npm run memo` | 미리보기를 피드백 모드(`?memo=1`)로 열기 |
| `npm run index` | 첫 화면 `index.html` 과 왼쪽 목차 `assets/toc.js` 다시 만들기 |
| `npm run notes` | 아직 없는 단원 노트 빈 페이지와 Word 원고 만들기 |
