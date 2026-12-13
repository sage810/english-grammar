# Word 원고 → 단원 노트(HTML) 반영: python -I scripts/note_sync.py "노트 원고/동사/4 시제.docx" verb/4
# - 원고 한 개 = 단원 한 개. 안에 주제가 쭉 이어진다: 제목(4.1 …) → 위치 줄(·중요도·토익 포인트) → 제목 1(칸 이름)
#   → 글머리 목록(단계 = 들여쓰기, 굵게 = 용어) · 그림 · 표 → 다음 제목(4.2 …) …
# - 단원 페이지(verb/4/index.html)에서 원고에 있는 주제마다 <article id="n-4-1"> 의 공부 칸만 바꾼다. 머리·이전/다음·목차는 그대로
# - 분홍 [원본과 다름 …] 글 → <span class="fix">, 밑줄 → <mark>, 그림은 단원 폴더에 4-1-fig-1.png … 로 저장
# - 원고 제목이 노트 제목과 다르면 알리기만 한다 (목차 이름은 scripts/index-data.json 에서 고친다)
import sys, os, re, zipfile, struct, html
import xml.etree.ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
WP = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
PR = '{http://schemas.openxmlformats.org/package/2006/relationships}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
SITE_URL = 'https://sage810.github.io/english-grammar/'
FIX_COLOR = 'A3356B'
MUTED = '5F4F86'
EMPTY = '아직 비어 있어요.'
HILITE = {'yellow': 'hy', 'magenta': 'hp', 'red': 'hp', 'green': 'hm', 'darkCyan': 'hm', 'darkGreen': 'hm', 'darkMagenta': 'hv', 'blue': 'hs', 'cyan': 'hs', 'darkBlue': 'hs'}   # Word 형광펜 색 → 노트 형광펜 class
SHADE = {'FDEEB5': 'hy', 'FBD9E7': 'hp', 'CDEEE0': 'hm', 'E2D7F8': 'hv', 'CDE4F8': 'hs'}   # 원고의 '형광 …' 글자 스타일(또는 같은 색 글자 음영) → 노트 형광펜 class
NUM_NOTE = '※ 번호 매기는 방식'   # 원고 맨 뒤 안내 — 이 줄부터는 노트에 반영하지 않는다
OUTLINE = re.compile(r'\d+\.\s|\(\d+\)|[①-⑳]')   # 원고 번호 단계 머리 (1. › (1) › ①)
e = html.escape
sys.stdout.reconfigure(errors='replace')   # 콘솔이 cp949 라도 '—' 같은 글자에서 멈추지 않게


# ── Word → 모형 ──────────────────────────────────────────────
def img_size(b):
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', b[16:24])
    if b[:2] == b'\xff\xd8':
        i = 2
        while i < len(b):
            m, l = b[i + 1], struct.unpack('>H', b[i + 2:i + 4])[0]
            if m in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack('>HH', b[i + 5:i + 9]); return w, h
            i += 2 + l
    return 0, 0


def omml(el):
    # Word 수식(OMML) → (HTML, 글자). 아래·위첨자, 분수(a/b), 괄호, 근호만 다루고 나머지는 안의 글자를 잇는다
    tag = el.tag.split('}')[1]
    if tag.endswith('Pr'): return '', ''
    if tag == 't': return e(el.text or ''), el.text or ''
    part = lambda name: omml(el.find(M + name)) if el.find(M + name) is not None else ('', '')
    if tag in ('sSub', 'sSup'):
        (bh, bt), (sh, st) = part('e'), part('sub' if tag == 'sSub' else 'sup')
        tg = 'sub' if tag == 'sSub' else 'sup'
        return f'{bh}<{tg}>{sh}</{tg}>', bt + st
    if tag == 'f':
        (nh, nt), (dh, dt) = part('num'), part('den')
        return f'{nh}/{dh}', f'{nt}/{dt}'
    if tag == 'd':
        pr = el.find(M + 'dPr')
        get = lambda k, d: (pr.find(M + k).get(M + 'val') if pr is not None and pr.find(M + k) is not None else d)
        beg, end = get('begChr', '('), get('endChr', ')')
        es = [omml(x) for x in el.findall(M + 'e')]
        return e(beg) + ', '.join(h for h, _ in es) + e(end), beg + ', '.join(t for _, t in es) + end
    if tag == 'rad':
        h, t = part('e'); return f'√({h})', f'√({t})'
    if tag == 'func':
        (fh, ft), (xh, xt) = part('fName'), part('e')
        return f'{fh} {xh}', f'{ft} {xt}'
    hs, ts = [], []
    for c in el:
        h, t = omml(c); hs.append(h); ts.append(t)
    return ''.join(hs), ''.join(ts)


def docx_to_model(path, note_dir=None):
    z = zipfile.ZipFile(path)
    doc = ET.fromstring(z.read('word/document.xml'))
    styles = {}
    rstyle_hl = {}   # 글자 스타일 id → 형광펜 class (스타일의 음영 색으로 알아본다)
    if 'word/styles.xml' in z.namelist():
        for st in ET.fromstring(z.read('word/styles.xml')).findall(W + 'style'):
            styles[st.get(W + 'styleId')] = st.find(W + 'name').get(W + 'val').lower()
            sh = st.find(f'{W}rPr/{W}shd')
            if st.get(W + 'type') == 'character' and sh is not None and (sh.get(W + 'fill') or '').upper() in SHADE:
                rstyle_hl[st.get(W + 'styleId')] = SHADE[sh.get(W + 'fill').upper()]
    fmt = {}   # (numId, ilvl) → 'bullet' | 'decimal' …
    lvl_left = {}   # (numId, ilvl) → 목록 정의의 왼쪽 들여쓰기 (단계는 Word 에 보이는 들여쓰기로 정한다)
    if 'word/numbering.xml' in z.namelist():
        n = ET.fromstring(z.read('word/numbering.xml'))
        absn = {a.get(W + 'abstractNumId'): a for a in n.findall(W + 'abstractNum')}
        for num in n.findall(W + 'num'):
            a = absn.get(num.find(W + 'abstractNumId').get(W + 'val'))
            if a is None: continue
            for lv in a.findall(W + 'lvl'):
                key = (num.get(W + 'numId'), lv.get(W + 'ilvl'))
                nf = lv.find(W + 'numFmt'); lt = lv.find(W + 'lvlText')
                fmt[key] = nf.get(W + 'val') if nf is not None else 'bullet'
                if lt is not None and not lt.get(W + 'val'): fmt[key] = 'bullet'   # 번호 글자가 없는 단계는 글머리로
                li = lv.find(f'{W}pPr/{W}ind')
                if li is not None and (li.get(W + 'left') or li.get(W + 'start')):
                    lvl_left[key] = int(li.get(W + 'left') or li.get(W + 'start'))
    rels = {}
    if 'word/_rels/document.xml.rels' in z.namelist():
        for r in ET.fromstring(z.read('word/_rels/document.xml.rels')).findall(PR + 'Relationship'):
            rels[r.get('Id')] = r.get('Target')

    def style(p):
        s = p.find(f'{W}pPr/{W}pStyle')
        return styles.get(s.get(W + 'val'), s.get(W + 'val').lower()) if s is not None else 'normal'

    def run_fmt(r):
        rp = r.find(W + 'rPr'); b = False; u = False; color = ''
        if rp is not None:
            x = rp.find(W + 'b'); b = x is not None and x.get(W + 'val') not in ('0', 'false')
            x = rp.find(W + 'u'); u = x is not None and x.get(W + 'val') not in ('none', '0', 'false')
            x = rp.find(W + 'highlight')   # Word 형광펜: 노랑 → hy, 분홍(자홍·빨강) → hp, 연두·청록 → hm, 자주 → hv(보라), 파랑·옥색 → hs(하늘) (밑줄보다 먼저)
            if x is not None: u = HILITE.get(x.get(W + 'val'), u)
            x = rp.find(W + 'rStyle')   # '형광 노랑' 같은 글자 스타일, 또는 같은 색을 직접 넣은 글자 음영
            if x is not None: u = rstyle_hl.get(x.get(W + 'val'), u)
            x = rp.find(W + 'shd')
            if x is not None: u = SHADE.get((x.get(W + 'fill') or '').upper(), u)
            c = rp.find(W + 'color'); color = (c.get(W + 'val') or '').upper() if c is not None else ''
        return b, u, color

    images = []

    def para_runs(p):
        out = []
        def add(t, b=False, fix=False, href=None, color='', u=False):
            if out and not out[-1].get('br') and not out[-1].get('html') and (out[-1]['b'], out[-1]['fix'], out[-1].get('href'), out[-1].get('u', False)) == (b, fix, href, u):
                out[-1]['t'] += t
            else:
                out.append({'t': t, 'b': b, 'fix': fix, 'href': href, 'color': color, 'u': u})
        def walk_run(r, href=None):
            b, u, color = run_fmt(r)
            for c in r:
                tag = c.tag.split('}')[1]
                if tag == 't': add(c.text or '', b, color == FIX_COLOR, href, color, u)
                elif tag == 'tab': add(' ', b, color == FIX_COLOR, href, color, u)
                elif tag == 'br': out.append({'br': True})
                elif tag == 'drawing':
                    blip = c.find('.//' + A + 'blip')
                    if blip is not None:
                        images.append(blip.get(R + 'embed'))
                        out.append({'img': blip.get(R + 'embed'),
                                    'alt': (c.find('.//' + WP + 'docPr').get('descr') or '') if c.find('.//' + WP + 'docPr') is not None else ''})
        def math(m):   # Word 수식 → 글자 하나 (아래첨자·분수·괄호 정도만)
            h, t = omml(m)
            out.append({'t': t, 'html': h, 'b': False, 'fix': False, 'href': None, 'color': ''})
        for c in p:
            tag = c.tag.split('}')[1]
            if tag == 'r': walk_run(c)
            elif tag == 'hyperlink':
                tgt = rels.get(c.get(R + 'id'), '')
                for r in c.findall(W + 'r'): walk_run(r, tgt or None)
            elif tag == 'oMath': math(c)
            elif tag == 'oMathPara':
                for m in c.findall(M + 'oMath'): math(m)
        return out

    model = {'items': []}   # 주제마다 {'no': '4.1', 'title': '4.1 …', 'sections': […]}
    item = None
    sec = None
    stack = []          # [(level, list block)]
    last_img = None     # 바로 앞 문단이 그림이면 그 figure (설명 붙이기용)
    n_img = 0

    def save_img(rid, alt):
        nonlocal n_img
        target = rels.get(rid, '')
        data = z.read('word/' + target) if target else b''
        ext = '.png' if data[:4] == b'\x89PNG' else '.jpeg' if data[:2] == b'\xff\xd8' else '.gif' if data[:3] == b'GIF' else os.path.splitext(target)[1].lower() or '.png'
        n_img += 1
        name = f'{item["no"].replace(".", "-")}-fig-{n_img}{ext}'
        if note_dir:
            open(os.path.join(note_dir, name), 'wb').write(data)
        w, h = img_size(data)
        return {'t': 'img', 'src': name, 'w': w, 'h': h, 'alt': alt, 'caption': ''}

    body = doc.find(W + 'body')
    for el in body:
        tag = el.tag.split('}')[1]
        if tag == 'tbl':
            if sec is None: continue
            rows = []
            for tr in el.findall(W + 'tr'):
                row = []
                for tc in tr.findall(W + 'tc'):
                    shd = tc.find(f'{W}tcPr/{W}shd')
                    th = shd is not None and (shd.get(W + 'fill') or 'auto').lower() not in ('auto', 'ffffff')
                    cell = []
                    for i, p in enumerate(tc.findall(W + 'p')):
                        if i: cell.append({'br': True})
                        cell += [r for r in para_runs(p) if 'img' not in r]
                    if th:   # 머리칸은 원래 굵으니 굵게 표시는 뺀다
                        cell = [dict(r, b=False) if not r.get('br') else r for r in cell]
                    row.append({'th': th, 'runs': cell})
                rows.append(row)
            sec['blocks'].append({'t': 'table', 'rows': rows}); stack = []; last_img = None
            continue
        if tag != 'p': continue
        st = style(el)
        runs = para_runs(el)
        text = ''.join(r.get('t', '') for r in runs).strip()
        if text.startswith(NUM_NOTE): break
        imgs = [r for r in runs if 'img' in r]
        runs = [r for r in runs if 'img' not in r]
        if st == 'title':
            m = re.match(r'(\d+\.\d+)\s', text + ' ')
            if m:   # 새 주제 (번호가 한 단계인 제목은 단원 이름이라 넘어간다)
                item = {'no': m.group(1), 'title': text, 'sections': []}; model['items'].append(item)
                sec = None; stack = []; last_img = None; n_img = 0
            continue
        if item is None:
            continue
        if st == 'heading 1':
            sec = {'name': text, 'blocks': []}; item['sections'].append(sec); stack = []; last_img = None; continue
        if sec is None:
            continue   # 위치 줄·중요도·토익 포인트 (머리는 목차 데이터에서 만든다)
        if st in ('heading 2', 'heading 3'):
            if text: sec['blocks'].append({'t': 'h3' if st == 'heading 2' else 'h4', 'text': text})
            stack = []; last_img = None; continue
        num = el.find(f'{W}pPr/{W}numPr')
        ind = el.find(f'{W}pPr/{W}ind')
        left = int(ind.get(W + 'left') or ind.get(W + 'start') or 0) if ind is not None else 0
        if imgs:
            for im in imgs:
                fig = save_img(im['img'], im['alt'])
                lvl = max(0, round(left / 400) - 1) if left else None
                if num is not None:   # 목록 항목 안에 든 그림 → 그 단계의 앞 항목에 붙인다
                    nid = num.find(W + 'numId').get(W + 'val'); il = num.find(W + 'ilvl')
                    ilv = il.get(W + 'val') if il is not None else '0'
                    lvl = max(0, round(lvl_left[(nid, ilv)] / 400) - 1) if (nid, ilv) in lvl_left else int(ilv)
                host = None
                if lvl is not None and stack:
                    for lv, lst in reversed(stack):
                        if lv <= lvl and lst['items']: host = lst['items'][-1]; break
                if host is not None: host['figs'].append(fig)
                else: sec['blocks'].append(fig); stack = []
                last_img = fig
            continue
        if last_img is not None and text and num is None and all(r.get('br') or r.get('color') == MUTED for r in runs):
            last_img['caption'] = text; last_img = None; continue
        last_img = None
        if not text:
            continue
        if num is not None:
            nid = num.find(W + 'numId').get(W + 'val')
            il = num.find(W + 'ilvl'); lvl = int(il.get(W + 'val')) if il is not None else 0
            ordered = fmt.get((nid, str(lvl)), 'bullet') != 'bullet'
            li_left = lvl_left.get((nid, str(lvl)))
            if li_left: lvl = max(0, round(li_left / 400) - 1)   # 단계 = 목록 서식의 들여쓰기 (400 마다 한 단계, 다른 목록을 섞어 써도 Word 에 보이는 깊이대로)
            if text == EMPTY: continue
            while stack and stack[-1][0] > lvl: stack.pop()
            if not stack or stack[-1][0] < lvl:
                new = {'t': 'list', 'ordered': ordered, 'items': []}
                if stack and stack[-1][1]['items']:
                    stack[-1][1]['items'][-1]['children'].append(new)
                elif not stack:
                    sec['blocks'].append(new)
                else:
                    new = stack[-1][1]   # 단계를 건너뛴 경우: 같은 목록에 넣는다
                stack.append((lvl, new))
            stack[-1][1]['items'].append({'runs': clean(runs), 'children': [], 'figs': []})
            continue
        if text.lstrip().startswith('-') and not text.lstrip().startswith('--'):   # 글머리표 대신 직접 친 '-' 로 시작하는 줄 → 글머리표 항목
            body = clean(runs)
            body = clean([dict(body[0], t=body[0]['t'][1:])] + body[1:])
            if not (stack and stack[0][1].get('dash')):
                new = {'t': 'list', 'ordered': False, 'items': [], 'dash': True}; sec['blocks'].append(new); stack = [(0, new)]
            stack = stack[:1]; stack[0][1]['items'].append({'runs': body, 'children': [], 'figs': []}); continue
        first = int(ind.get(W + 'firstLine') or 0) if ind is not None else 0
        first = first or ''.join(r.get('t', '') for r in runs)[:1] == ' '   # 줄 맨 앞 Tab·공백도 첫 줄 들여쓰기로 본다
        if stack and (left or (first and stack[0][1].get('dash'))) and text != EMPTY:   # 목록 안에서 번호 없이 들여쓴 계속 줄 → 그 깊이의 앞 항목에 줄바꿈으로 붙인다 ('-' 항목 뒤는 첫 줄 들여쓰기도)
            lvl = max(0, round(left / 400) - 1)
            host = next((lst['items'][-1] for lv, lst in reversed(stack) if lv <= lvl and lst['items']), None)
            if host is not None:
                host['runs'] += [{'t': '', 'br': True}] + clean(runs); continue
        stack = []
        if text == EMPTY: continue
        groups, cur = [], []   # 줄 바꿈 뒤에 번호(1. (1) ①)가 오면 거기서 문단을 나눈다 — 번호 단계 들여쓰기가 맞게
        for r in runs:
            if r.get('br'):
                groups.append(cur); cur = []; continue
            cur.append(r)
        groups.append(cur)
        blocks = []
        for g in groups:
            gt = ''.join(r.get('t', '') for r in g).lstrip()
            if blocks and not OUTLINE.match(gt): blocks[-1] += [{'br': True}] + g
            else: blocks.append(g)
        for i, g in enumerate(blocks):
            raw = ''.join(r.get('t', '') for r in g if not r.get('br'))
            lead = 0 if i else len(raw) - len(raw.lstrip(' '))   # 문단 맨 앞 공백·Tab 들여쓰기는 살린다
            if clean(g): sec['blocks'].append({'t': 'p', 'runs': ([{'t': ' ' * lead}] if lead else []) + clean(g)})
    for it in model['items']:
        for s in it['sections']:
            if not s['blocks']: s['blocks'] = [{'t': 'empty'}]
    return model


def clean(runs):
    out = [dict(r) for r in runs]
    while out and not out[0].get('br') and not out[0]['t'].strip(): out.pop(0)
    while out and not out[-1].get('br') and not out[-1]['t'].strip(): out.pop()
    if out and not out[0].get('br'): out[0]['t'] = out[0]['t'].lstrip()
    if out and not out[-1].get('br'): out[-1]['t'] = out[-1]['t'].rstrip()
    return out


# ── 모형 → HTML ──────────────────────────────────────────────
def runs_html(runs):
    h = ''
    for r in runs:
        if r.get('br'): h += '<br>'; continue
        if r.get('html'): h += r['html']; continue
        t = r['t']
        if not h or h.endswith('<br>'):   # 줄 맨 앞 공백·Tab = 원고의 들여쓰기 → 보이는 빈칸으로 (언제나 살린다)
            n = len(t) - len(t.lstrip(' '))
            if n: h += '&nbsp;' * n; t = t[n:]
        if r.get('fix'):
            inner = t.strip().strip('[]').strip()
            h += (' ' if h and not h.endswith(' ') else '') + f'<span class="fix">{e(inner)}</span>'
            continue
        x = e(t)
        href = r.get('href')
        if href:
            if href.startswith(SITE_URL):
                href = '../../' + href[len(SITE_URL):]   # 이 사이트 안 링크는 상대 주소로
            x = f'<a href="{e(href)}">{x}</a>'
        if r.get('b'):
            lead = len(x) - len(x.lstrip(' ')); trail = len(x) - len(x.rstrip(' '))
            x = ' ' * lead + f'<strong>{x.strip(" ")}</strong>' + ' ' * trail if x.strip(' ') else x
        if r.get('u'):
            lead = len(x) - len(x.lstrip(' ')); trail = len(x) - len(x.rstrip(' '))
            cls = f' class="{r["u"]}"' if isinstance(r['u'], str) else ''
            x = ' ' * lead + f'<mark{cls}>{x.strip(" ")}</mark>' + ' ' * trail if x.strip(' ') else x
        h += x
    while True:   # 같은 색 형광펜이 띄어쓰기만 두고 이어지면 한 줄로 잇는다 (굵게가 섞여 run 이 나뉜 경우)
        h2 = re.sub(r'(<mark class="(h.)">(?:(?!</?mark).)*)</mark>( +)<mark class="\2">', r'\1\3', h)
        if h2 == h: return h
        h = h2


def gloss_html(top, bottom):
    # 암기 줄 짝맞춤: 밑줄 글자가 있는 한 칸 줄 + 바로 아래 영어 줄 → 밑줄 글자마다 영어 덩어리 하나씩 위아래로 묶는다.
    # 영어는 처음엔 보이고 누르면 가려진다(체크박스, 다시 누르면 보임). 짝맞춤 줄이 든 표 바로 아래(표 밖)엔 모두 가리기·보이기 버튼
    # 영어는 공백으로 나누되 쉼표 뒤 공백(decide, decline)은 한 덩어리. 개수가 안 맞으면 None (원래대로 두 줄)
    if len(top) != 1 or len(bottom) != 1 or top[0]['th'] or bottom[0]['th']: return None
    tr, br = top[0]['runs'], bottom[0]['runs']
    if not any(r.get('u') for r in tr) or any(r.get('br') or r.get('html') for r in tr + br) or any(r.get('u') for r in br): return None
    # 밑줄 덩어리는 한글 한 글자마다 한 짝(레인디어 → 레·인·디·어), 숫자·기호는 앞 글자에 붙는다(딘2). 첫 밑줄 앞 글자(<)는 첫 짝에 붙인다
    segs, pre = [], []
    for r in tr:
        if r.get('u') and r['t'].strip():
            for ch in r['t']:
                if '가' <= ch <= '힣' or not segs: segs.append([dict(r, t=ch)])
                elif segs[-1][-1].get('u'): segs[-1][-1]['t'] += ch
                else: segs[-1].append(dict(r, t=ch))
            if pre: segs[0][:0] = pre; pre = []
        elif segs: segs[-1].append(r)
        else: pre.append(r)
    eng = ''.join(r['t'] for r in br).strip()
    words = re.split(r'(?<!,)\s+', eng)
    if len(words) != len(segs): words = re.split(r'\s*,\s*', eng)   # 모든 단어를 쉼표로 이은 줄(recommend, include, …)은 쉼표로 나눈다
    if len(words) != len(segs) or len(segs) < 2: return None
    return '<span class="gloss">' + ''.join(
        f'<span class="g"><span class="k">{runs_html(clean(sg))}</span><label class="e"><input type="checkbox" aria-label="영어 보기" checked><span>{e(w)}</span></label></span>' for sg, w in zip(segs, words)) + '</span>'


def gloss_buttons():
    js = "this.parentElement.previousElementSibling.querySelectorAll('.gloss input').forEach(x=>x.checked=%s)"
    return (f'<div class="gloss-ctl"><button type="button" onclick="{js % "false"}">모두 가리기</button>'
            f'<button type="button" onclick="{js % "true"}">모두 보이기</button></div>')


def fig_html(f, ind):
    size = f' width="{f["w"]}" height="{f["h"]}"' if f.get('w') else ''
    alt = f.get('alt') or f.get('caption') or '그림'
    cap = f'\n{ind}  <figcaption>{e(f["caption"])}</figcaption>' if f.get('caption') else ''
    return f'{ind}<figure>\n{ind}  <img src="{e(f["src"])}"{size} alt="{e(alt)}">{cap}\n{ind}</figure>'


def list_html(l, ind):
    tag = 'ol' if l['ordered'] else 'ul'
    lines = [f'{ind}<{tag}>']
    for it in l['items']:
        inner = runs_html(it['runs'])
        subs = [list_html(c, ind + '    ') for c in it['children']] + [fig_html(f, ind + '    ') for f in it['figs']]
        if subs:
            lines.append(f'{ind}  <li>{inner}\n' + '\n'.join(subs) + f'\n{ind}  </li>')
        else:
            lines.append(f'{ind}  <li>{inner}</li>')
    lines.append(f'{ind}</{tag}>')
    return '\n'.join(lines)


def block_html(b, ind):
    t = b['t']
    if t == 'empty': return f'{ind}<p class="empty">{EMPTY}</p>'
    if t in ('h3', 'h4'):   # 원고 제목 2·3 → 칸 안 소제목 h4·h5 (h2 = 주제, h3 = 칸 이름)
        tag = {'h3': 'h4', 'h4': 'h5'}[t]
        return f'{ind}<{tag}>{e(b["text"])}</{tag}>'
    if t == 'p': return f'{ind}<p>{runs_html(b["runs"])}</p>'
    if t == 'list': return list_html(b, ind)
    if t == 'img': return fig_html(b, ind)
    if t == 'table':
        rows = b['rows']; head = rows[0] if rows and all(c['th'] for c in rows[0]) else None
        out = [f'{ind}<table>']
        if head:
            out.append(f'{ind}  <thead><tr>' + ''.join(f'<th scope="col">{runs_html(c["runs"])}</th>' for c in head) + '</tr></thead>')
            rows = rows[1:]
        out.append(f'{ind}  <tbody>')
        i = 0; glossed = False
        while i < len(rows):
            r = rows[i]
            g = gloss_html(r, rows[i + 1]) if i + 1 < len(rows) else None
            if g:
                out.append(f'{ind}    <tr><td>{g}</td></tr>'); i += 2; glossed = True; continue
            out.append(f'{ind}    <tr>' + ''.join((f'<th scope="row">{runs_html(cell_indent(c["runs"]))}</th>' if c['th'] else f'<td>{runs_html(cell_indent(c["runs"]))}</td>') for c in r) + '</tr>')
            i += 1
        out.append(f'{ind}  </tbody>\n{ind}</table>')
        if glossed:
            out.append(ind + gloss_buttons())
        return '\n'.join(out)
    return ''


def cell_indent(runs):
    # 표 칸 안에서 들여쓰기 없이 (1) 로 시작하는 줄은 4칸, ① 은 8칸 들여쓴다 (번호 단계 규칙, 피드백). 이미 들여쓴 줄은 그대로
    out, start = [], True
    for r in runs:
        if r.get('br'): out.append(r); start = True; continue
        t = r.get('t', '')
        if start and t:
            n = 4 if re.match(r'\(\d+\)', t) else 8 if re.match('[①-⑳]', t) else 0
            if n: r = dict(r, t=' ' * n + t)
            start = False
        out.append(r)
    return out


def example_block(bl, k):
    # [예문] 문단 → 누르면 접고 펴는 <details>(처음엔 접힘, 피드백). 바로 아래 보통 문단들을 다음 표·목록·번호·[예문] 전까지 담는다
    if bl[k]['t'] != 'p' or ''.join(r.get('t', '') for r in bl[k]['runs']).strip() != '[예문]': return None
    j = k + 1
    while j < len(bl) and bl[j]['t'] == 'p' and outline_depth(bl[j]) is None and example_block(bl, j) is None: j += 1
    if j == k + 1: return None
    lines = bl[k + 1:j]
    ko = [bool(re.search('[가-힣]', ''.join(r.get('t', '') for r in b['runs']))) for b in lines]
    n = ko.count(False)   # 영어 문장 수
    html = [block_html(b, '          ') for b in lines]
    for i in range(len(lines) - 1):   # 영어 문장 바로 다음 한국어 해석은 영어 쪽으로 붙인다 (피드백)
        if not ko[i] and ko[i + 1]:
            html[i] = html[i].replace('<p>', '<p class="en">', 1); html[i + 1] = html[i + 1].replace('<p>', '<p class="ko">', 1)
    body = '\n'.join(html)
    return j, (f'        <details class="ex">\n          <summary>[예문]<span class="cnt">{n}문장</span></summary>\n'
               f'{body}\n        </details>')


def outline_depth(b):
    # 원고 번호 단계: 1. → 0, (1) → 1, ① → 2. 그 아래 글은 다음 번호가 나올 때까지 같은 단계로 들여쓴다 (소제목이 나오면 0)
    if b['t'] in ('h3', 'h4'): return 0
    if b['t'] != 'p': return None
    t = ''.join(r.get('t', '') for r in b['runs'] if not r.get('br')).lstrip()
    if re.match(r'\d+\.\s', t): return 0
    if re.match(r'\(\d+\)', t): return 1
    if re.match('[①-⑳]', t): return 2
    return None


def sections_html(sections, slug):
    if not sections:
        sections = [{'name': '', 'blocks': [{'t': 'empty'}]}]
    out = []
    for i, s in enumerate(sections):
        parts, bl = [], s['blocks']
        k = 0; depth = 0
        while k < len(bl):
            d = outline_depth(bl[k])
            if d is not None: depth = d
            run = 0
            while k + run < len(bl) and bl[k + run]['t'] == 'img': run += 1
            ex = example_block(bl, k)
            if ex:
                k, html = ex
            elif run >= 2:   # 그림이 연달아 있으면 가로 한 줄로 (<div class="figs">)
                html = '        <div class="figs">\n' + '\n'.join(fig_html(f, '          ') for f in bl[k:k + run]) + '\n        </div>'
                k += run
            else:
                html = block_html(bl[k], '        ')
                if d in (0, 1) and bl[k]['t'] == 'p': html = html.replace('<p>', f'<p class="n{d + 1}">', 1)   # 1. 2. 3. → n1, (1) (2) → n2 번호 문단 (크기·여백)
                k += 1
            if depth and parts and parts[-1][0] == depth: parts[-1][1].append(html)
            else: parts.append((depth, [html]))
        parts = ['\n'.join(h) if not dp else f'        <div class="in{dp}">\n' + '\n'.join(h) + '\n        </div>' for dp, h in parts]
        out.append(f'      <section class="part" id="s-{slug}-{i + 1}">\n        <h3>{e(s["name"])}</h3>\n' +
                   '\n'.join(parts) + '\n      </section>')
    return '\n'.join(out)


MARK = '      <!-- 칸:'   # 단원 페이지의 주제마다 이 줄 아래부터 </article> 앞까지가 공부 칸
END = '    </article>'

def write_item(s, slug, sections):
    a = s.index(f'<article class="topic" id="n-{slug}">')
    i = s.index(MARK, a); j = s.index('\n', i) + 1; k = s.index(END, j)
    return s[:j] + sections_html(sections, slug) + '\n' + s[k:]


if __name__ == '__main__':
    docx, area_dir = sys.argv[1], sys.argv[2]
    f = os.path.join(area_dir, 'index.html')
    page = open(f, encoding='utf-8').read()
    m = docx_to_model(docx)   # 먼저 읽기만 해서 원고에 있는 주제를 안다
    for old in os.listdir(area_dir):
        hit = re.match(r'(\d+-\d+)-fig-\d+\.(png|jpe?g|gif)$', old)
        if hit and hit.group(1) in {it['no'].replace('.', '-') for it in m['items']}:
            os.remove(os.path.join(area_dir, old))
    m = docx_to_model(docx, area_dir)
    done = []
    for it in m['items']:
        slug = it['no'].replace('.', '-')
        if f'id="n-{slug}"' not in page:
            print(f'! 원고의 "{it["title"]}" 은 이 단원 페이지에 없어서 건너뛰어요')
            continue
        name = re.search(rf'id="n-{slug}">\s*<div class="topic-head">.*?<h2 class="cr">(.*?)</h2>', page, re.S)
        if name and it['title'] != f'{it["no"]} {html.unescape(name.group(1))}':
            print(f'! 원고 제목이 노트 제목과 달라요: 원고 "{it["title"]}" / 노트 "{it["no"]} {html.unescape(name.group(1))}" — 목차 이름은 scripts/index-data.json 에서 고칩니다')
        page = write_item(page, slug, it['sections'])
        done.append(it['no'])
    missing = [x.replace('-', '.') for x in re.findall(r'<article class="topic" id="n-([\d-]+)">', page) if x.replace('-', '.') not in done]
    if missing:
        print('! 원고에 없어서 그대로 둔 주제:', ', '.join(missing))
    open(f, 'w', encoding='utf-8', newline='\n').write(page)
    print('반영:', f, '| 주제', ', '.join(done))
