# 단원 노트 빈 페이지와 Word 원고 만들기: python -I scripts/make_notes.py scripts/index-data.json [--docx]
# - 단원마다 <묶음 id>/<단원번호>/index.html (주제마다 빈 공부 칸). --docx 를 붙이면 '노트 원고/<묶음 이름>/<단원번호> <단원 이름>.docx' 도
# - 이미 있는 파일은 건드리지 않는다 (채운 노트·원고를 덮어쓰지 않게). 목차에 단원을 더했을 때 다시 돌리면 없는 것만 생긴다
# - 공부 칸은 scripts/note_sync.py 가 Word 원고에서 채우고, 첫 화면과 왼쪽 목차는 scripts/gen_index.py 가 만든다
import sys, os, json, html

DATA = json.load(open(sys.argv[1], encoding='utf-8'))
SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAFTS = os.path.join(SITE, '노트 원고')
EMPTY = '아직 비어 있어요.'
e = html.escape
stars = lambda n: '★' * n + '☆' * (5 - n)
UNITS = [(s, a) for s in DATA for a in s['areas']]   # 이전·다음 단원은 묶음을 넘어 1 → 16 순서


def page(k):
    s, a = UNITS[k]
    u = a['no']
    o = []
    w = o.append
    w('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n')
    w(f'<title>{u}단원 {e(a["name"])} · 영문법</title>\n<link rel="stylesheet" href="../../assets/note.css">\n<link rel="stylesheet" href="../../assets/sidebar.css">\n</head>\n')
    w(f'<body class="s-{s["id"]}" style="--accent:{s["accent"]};--tint:{s["tint"]}">\n<div class="window">\n  <header class="titlebar">\n')
    w(f'    <a class="home cr" href="../../index.html#{s["id"]}">영문법</a>\n    <nav class="bar" aria-label="묶음">\n      <div class="tabs">\n')
    for t in DATA:
        cur = ' aria-current="true"' if t is s else ''
        w(f'        <a class="tab cr" href="../../index.html#{t["id"]}" style="--accent:{t["accent"]}"{cur}>{e(t["name"])}</a>\n')
    w('      </div>\n    </nav>\n  </header>\n  <main>\n')
    w(f'    <div class="note-head"><span class="big cr">{u}단원</span><h1 class="cr">{e(a["name"])}</h1><span class="meta">{e(s["name"])} · 주제 {len(a["items"])}개</span></div>\n')
    if a.get('desc'):
        w(f'    <p class="note-desc">{e(a["desc"])}</p>\n')
    for ii, it in enumerate(a['items'], 1):
        slug = f'{u}-{ii}'
        w(f'\n    <article class="topic" id="n-{slug}">\n')
        w(f'      <div class="topic-head"><span class="no cr">{u}.{ii}</span><h2 class="cr">{e(it["t"])}</h2></div>\n')
        tags = f'<li class="star" title="중요도 {it["star"]} / 5">{stars(it["star"])}</li>' + ('<li title="듣기(Part 1·2)에서 주로 중요">LC</li>' if it.get('lc') else '')
        w(f'      <ul class="tags" aria-label="중요도">{tags}</ul>\n')
        if it['d']:
            w('      <ul class="det" aria-label="토익 포인트">' + ''.join(f'<li><span class="br" aria-hidden="true">└</span><span>{e(x)}</span></li>' for x in it['d']) + '</ul>\n')
        w(f'      <!-- 칸: Word 원고(노트 원고/…/{u} ….docx)를 반영하면 이 줄 아래 공부 칸이 바뀌어요 -->\n')
        w(f'      <section class="part" id="s-{slug}-1">\n        <h3>{e(it["t"])}</h3>\n        <p class="empty">{EMPTY}</p>\n      </section>\n    </article>\n')
    w('  </main>\n  <nav class="pager" aria-label="다른 단원으로 이동">\n')
    link = lambda j, cls, f: (f'<a class="{cls}" href="../../{UNITS[j][0]["id"]}/{UNITS[j][1]["no"]}/index.html">' + f.format(f'{UNITS[j][1]["no"]}단원 {e(UNITS[j][1]["name"])}') + '</a>'
                              if 0 <= j < len(UNITS) else f'<span class="{cls}"></span>')
    w(f'    {link(k - 1, "prev", "← {}")}\n    <a class="toc" href="../../index.html#{s["id"]}">목차</a>\n    {link(k + 1, "next", "{} →")}\n  </nav>\n</div>\n')
    w('<!-- 왼쪽 고정 목차: assets/toc.js + assets/sidebar.js -->\n<script src="../../assets/toc.js"></script>\n')
    w(f'<script src="../../assets/sidebar.js" data-root="../../" data-current="{u}"></script>\n')
    w('<!-- 수정 요청 메모(피드백 모드): 주소 끝에 ?memo=1 일 때만 켜짐. docs/feedback-mode.md -->\n<script src="../../tools/memo.js" defer></script>\n</body>\n</html>\n')
    return ''.join(o)


def draft(k, path):
    # 원고 서식 = note_sync.py 가 읽는 모양: 제목(4.1 이름) → 위치 줄 → 제목 1(칸 이름) → 글머리 목록(들여쓰기 400 마다 한 단계)
    from docx import Document
    from docx.shared import Pt, RGBColor
    from docx.oxml import parse_xml
    from docx.oxml.ns import qn, nsdecls
    s, a = UNITS[k]
    u = a['no']
    doc = Document()
    for name in ('Normal', 'Title', 'Heading 1'):
        st = doc.styles[name]
        st.font.name = '맑은 고딕'
        st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), '맑은 고딕')
    NUM = '90'   # 글머리 목록: 단계마다 • ◦ ▪ – (노트 화면과 같음)
    lvls = ''.join(f'<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="{"•◦▪–"[min(i, 3)]}"/><w:lvlJc w:val="left"/>'
                   f'<w:pPr><w:ind w:left="{400 * (i + 1)}" w:hanging="400"/></w:pPr></w:lvl>' for i in range(9))
    numbering = doc.part.numbering_part.element
    numbering.insert(0, parse_xml(f'<w:abstractNum {nsdecls("w")} w:abstractNumId="{NUM}"><w:multiLevelType w:val="hybridMultilevel"/>{lvls}</w:abstractNum>'))
    numbering.append(parse_xml(f'<w:num {nsdecls("w")} w:numId="{NUM}"><w:abstractNumId w:val="{NUM}"/></w:num>'))

    def where(text):
        r = doc.add_paragraph().add_run(text)
        r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x5F, 0x4F, 0x86)

    doc.add_paragraph(f'{u} {a["name"]}', style='Title')
    where(f'{s["name"]} › {u}단원' + (f' · {a["sub"]}' if a.get('sub') else ''))
    for ii, it in enumerate(a['items'], 1):
        doc.add_paragraph(f'{u}.{ii} {it["t"]}', style='Title')
        where(f'· 중요도 {stars(it["star"])}' + (' · LC(듣기)' if it.get('lc') else ''))
        for x in it['d']:
            where(f'└ {x}')
        doc.add_paragraph(it['t'], style='Heading 1')
        num = doc.add_paragraph(EMPTY)._p.get_or_add_pPr().get_or_add_numPr()
        num.get_or_add_ilvl().val = 0
        num.get_or_add_numId().val = int(NUM)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    doc.save(path)


made = []
for k, (s, a) in enumerate(UNITS):
    f = os.path.join(SITE, s['id'], str(a['no']), 'index.html')
    if not os.path.exists(f):
        os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, 'w', encoding='utf-8', newline='\n').write(page(k))
        made.append(os.path.relpath(f, SITE))
    if '--docx' in sys.argv:
        d = os.path.join(DRAFTS, s['name'], f'{a["no"]} {a["name"]}.docx')
        if not os.path.exists(d):
            draft(k, d)
            made.append(os.path.relpath(d, SITE))
sys.stdout.reconfigure(errors='replace')
print('만든 파일', len(made), '개' + (': ' + ', '.join(made) if made else ' (모두 이미 있음)'))
