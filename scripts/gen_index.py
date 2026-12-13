# 첫 화면(index.html) 만들기: python -I scripts/gen_index.py scripts/index-data.json index.html
# 묶음(탭)·단원·주제·중요도·토익 포인트는 index-data.json ('토익 대비 중학 영문법 학습 순서' 목차에서 옮김). 칸이 채워진 주제는 목차에서 자동으로 링크된다
# 노트는 단원마다 한 페이지(<묶음 id>/4/index.html)이고 주제는 그 안의 #n-4-1
# 왼쪽 고정 목차(사이드바)가 쓰는 assets/toc.js 도 함께 만든다 (첫 화면 + 단원 노트 16장 공통)
import sys, json, html

DATA = json.load(open(sys.argv[1], encoding='utf-8'))
OUT = sys.argv[2]
e = html.escape

n_areas = sum(len(s['areas']) for s in DATA)
n_items = sum(len(a['items']) for s in DATA for a in s['areas'])

# 단원 노트(<묶음 id>/4/index.html) 안 그 주제(<article id="n-4-1">)의 칸이 하나라도 채워졌으면 목차에서 링크한다
import os, re
SITE = os.path.dirname(os.path.abspath(OUT))
def area_rel(sid, u):
    return f"{sid}/{u}/index.html"
def note_href(sid, u, ii):
    rel = area_rel(sid, u)
    f = os.path.join(SITE, rel)
    if not os.path.exists(f):
        return None
    slug = f'{u}-{ii}'
    m = re.search(rf'<article class="topic" id="n-{slug}">(.*?)</article>', open(f, encoding='utf-8').read(), re.S)
    if not m:
        return None
    s = m.group(1)
    return f'{rel}#n-{slug}' if s.count('<section class="part"') > s.count('<p class="empty">') else None
n_linked = sum(1 for s in DATA for a in s['areas'] for ii in range(1, len(a['items']) + 1)
               if note_href(s['id'], a['no'], ii))

CSS = """
  @font-face{font-family:'CookieRun';font-weight:400;src:url(fonts/CookieRun-400.woff2) format('woff2');font-display:swap}
  @font-face{font-family:'CookieRun';font-weight:700;src:url(fonts/CookieRun-700.woff2) format('woff2');font-display:swap}
  @font-face{font-family:'CookieRun';font-weight:900;src:url(fonts/CookieRun-900.woff2) format('woff2');font-display:swap}
  @font-face{font-family:'Maplestory';font-weight:300;src:url(fonts/Maplestory-300.woff2) format('woff2');font-display:swap}
  @font-face{font-family:'Maplestory';font-weight:700;src:url(fonts/Maplestory-700.woff2) format('woff2');font-display:swap}
  :root{--ink:#4b3b6b;--paper:#fffdf7;--page:#e7e3f7;--grid:#d8d2ee;--soft:#fffaee;--muted:#5f4f86;--line:rgba(75,59,107,.16);--guide:rgba(75,59,107,.28);--sh:rgba(75,59,107,.18);--focus:#d9488f}
  *{box-sizing:border-box}
  body{margin:0;padding:24px 16px 48px;color:var(--ink);font-family:'Maplestory','Apple SD Gothic Neo','Malgun Gothic',sans-serif;font-weight:300;line-height:1.5;word-break:keep-all;overflow-wrap:break-word;
    background-color:var(--page);background-image:linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);background-size:28px 28px}
  a{color:inherit}
  :focus-visible{outline:3px solid var(--focus);outline-offset:2px}
  .cr{font-family:'CookieRun','Maplestory',sans-serif;font-weight:700}
  .window{max-width:1040px;margin:0 auto;background:var(--paper);border:4px solid var(--ink);border-radius:16px;box-shadow:8px 8px 0 rgba(75,59,107,.22)}
  /* 제목줄 */
  .titlebar{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;padding:16px 20px 0;border-bottom:4px solid var(--ink);border-radius:12px 12px 0 0;
    background:linear-gradient(90deg,#f9cade 0%,#d6c4f5 55%,#c4d8f7 100%)}
  .titlebar h1{margin:0;font-size:26px;line-height:1.2;white-space:nowrap}
  .count{margin-left:auto;padding:4px 12px;border:3px solid var(--ink);border-radius:9px;background:var(--paper);box-shadow:3px 3px 0 rgba(75,59,107,.25);font-size:14px;white-space:nowrap}
  /* 폴더 탭(피드백 시안 B): 제목줄 맨 아래 줄에서 제목줄 아래 테두리에 걸친다. 묶음마다 자기 색을 연하게 띠고, 고른 탭만 진한 색으로 솟는다. 단원 범위는 알약 꼬리표 */
  .tabs{display:flex;gap:6px;width:100%;margin-top:4px;align-items:flex-end}
  .tab{flex:1 1 auto;display:inline-flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:4px;min-height:58px;margin-bottom:-4px;padding:8px 14px;
    border:3px solid var(--ink);border-radius:12px 12px 0 0;background:color-mix(in srgb,var(--accent) 38%,var(--paper));color:var(--ink);font-size:16px;line-height:1.2;cursor:pointer}
  .tab .n{padding:1px 8px;border:2px solid var(--ink);border-radius:999px;background:var(--paper);font-family:'Maplestory',sans-serif;font-size:12px;line-height:1.4}
  .tab[aria-selected="true"]{min-height:68px;background:var(--accent);border-bottom-color:var(--accent)}
  /* 본문 */
  main{padding:20px 20px 32px}
  .notice{margin:0 0 20px;padding:12px 16px;border:3px solid var(--ink);border-radius:11px;background:var(--soft);font-size:15px;text-wrap:pretty}
  .panel[hidden]{display:none}
  .subject-head{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;padding:12px 16px;border:3px solid var(--ink);border-radius:12px;background:var(--accent);box-shadow:5px 5px 0 var(--sh)}
  .subject-head .big{font-size:28px;line-height:1}
  .subject-head h2{margin:0;font-size:26px;line-height:1.2}
  .subject-head .meta{margin-left:auto;font-size:15px}
  /* 단원 상자 + 두 단 목록 (시안 B): 번호 · 주제 · 별. 창이 넓으면 주제가 두 단으로 흐른다 */
  .area{margin-top:24px;border:3px solid var(--ink);border-radius:14px;background:var(--paper);box-shadow:5px 5px 0 var(--sh);overflow:hidden}
  .area-head{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;padding:12px 16px;border-bottom:3px solid var(--ink);background:var(--tint)}
  .area-head .no{font-size:18px}
  .area-head h3{margin:0;font-size:21px;line-height:1.3}
  .area-head h3 a{text-decoration:underline;text-decoration-color:var(--guide);text-decoration-thickness:2px;text-underline-offset:4px}
  .area-head .cnt{margin-left:auto;padding:4px 8px;border:2px solid var(--ink);border-radius:6px;background:#fff;font-size:13px;line-height:1;white-space:nowrap}
  .area-head .tagline{font-size:14px;color:var(--muted);text-wrap:pretty}
  .area-desc{margin:0;padding:12px 16px;border-bottom:2px dashed var(--guide);font-size:15px;text-wrap:pretty}
  .window{container-type:inline-size}
  .rows{list-style:none;margin:0;padding:6px 0}
  .item{display:grid;grid-template-columns:44px minmax(0,1fr) auto;column-gap:12px;align-items:center;min-height:44px;padding:6px 16px;break-inside:avoid;scroll-margin-top:16px}
  .item:target{background:var(--tint)}
  .item > .no{font-size:15px;color:var(--muted);font-variant-numeric:tabular-nums}
  .item .what{min-width:0;display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px}
  .item .name{font-family:'Maplestory',sans-serif;font-size:16px;font-weight:700;line-height:1.5;text-wrap:pretty;text-decoration:none}
  .item a.name{text-decoration:underline;text-decoration-color:var(--guide);text-decoration-thickness:2px;text-underline-offset:4px}
  .lc{padding:2px 6px;border:2px solid var(--accent);border-radius:6px;background:var(--tint);font-size:12px;line-height:1.3}
  /* 중요도 별 다섯 개(채운 별 = 점수). ★5 주제는 이름에 묶음 색 형광펜 */
  .stars{display:inline-flex;gap:2px;flex:none}
  .stars svg{width:15px;height:15px;stroke-linejoin:round}
  .stars .on{fill:var(--ink);stroke:var(--ink);stroke-width:1}
  .stars .off{fill:none;stroke:#8b7cb8;stroke-width:1.3}
  .item.top .name{background:linear-gradient(transparent 62%,var(--accent) 62%)}
  .notice.tip{margin:24px 0 0}
  @container (min-width:720px){
    .rows{columns:2;column-gap:0;column-rule:2px dashed var(--guide)}
  }
  /* 제목줄 한 줄(피드백 시안 A): 창이 넓으면 왼쪽에 제목·연결된 자료, 같은 줄 오른쪽에 폴더 탭 */
  @container (min-width:880px){
    .titlebar{display:grid;grid-template-columns:auto 1fr;column-gap:20px;padding-top:12px}
    .titlebar h1{grid-column:1;grid-row:1;align-self:end}
    .count{grid-column:1;grid-row:2;justify-self:start;align-self:start;margin:6px 0 12px;padding:2px 8px;border-width:2px;box-shadow:none;font-size:12px}
    .tabs{grid-column:2;grid-row:1 / 3;width:auto;margin-top:0;align-self:end}
    .tab{padding:8px 10px;font-size:15px}
  }
  /* 마우스가 있는 기기에서만 — 휴대폰에서 누른 뒤 색이 남지 않게 */
  @media (hover:hover){
    .tab[aria-selected="false"]:hover{background:color-mix(in srgb,var(--accent) 65%,var(--paper))}
    .item a.name:hover,.area-head h3 a:hover{text-decoration-color:var(--ink)}
  }
  @media (max-width:640px){
    .item{grid-template-columns:40px minmax(0,1fr) auto;padding:6px 12px}
    .item > .no{font-size:13px}
    .titlebar{padding-bottom:16px}
    .tabs{flex-wrap:wrap}
    .tab,.tab[aria-selected="true"]{flex:1 1 40%;min-height:58px;margin:0;border-radius:10px;border-bottom:3px solid var(--ink);overflow-wrap:anywhere}
  }
  @media (max-width:520px){
    body{padding:12px 12px 32px}
    .titlebar h1{font-size:22px}
    .count{margin-left:0}
    main{padding:16px 12px 24px}
  }
"""

JS = """
(function () {
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[role="tab"]'));
  var panels = Array.prototype.slice.call(document.querySelectorAll('[role="tabpanel"]'));
  var ids = tabs.map(function (t) { return t.dataset.id; });
  function select(id, focus) {
    tabs.forEach(function (t) {
      var on = t.dataset.id === id;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
      if (on && focus) t.focus();
    });
    panels.forEach(function (p) { p.hidden = p.id !== 'p-' + id; });
    if (window.CTSide) window.CTSide.openSubject(id);
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () {
      select(t.dataset.id);
      history.replaceState(null, '', '#' + t.dataset.id);
    });
    t.addEventListener('keydown', function (ev) {
      var d = ev.key === 'ArrowRight' ? 1 : ev.key === 'ArrowLeft' ? -1 : 0;
      if (!d) return;
      ev.preventDefault();
      var next = ids[(i + d + ids.length) % ids.length];
      select(next, true);
      history.replaceState(null, '', '#' + next);
    });
  });
  // 주소 끝: #basic·#verb … = 묶음, #u-4 = 그 단원 상자, #i-4-1 = 그 주제 줄
  function go() {
    var h = location.hash.slice(1);
    var row = /^(i-\\d+-\\d+|u-\\d+)$/.test(h) && document.getElementById(h);
    var id = row ? row.closest('[role="tabpanel"]').id.slice(2) : (ids.indexOf(h) >= 0 ? h : null);
    select(id || ids[0]);
    if (row) row.scrollIntoView({ block: 'start' });
  }
  window.addEventListener('hashchange', go);
  go();
})();
"""

out = []
w = out.append
w('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n')
w(f'<title>토익 대비 중학 영문법 공부 노트</title>\n<meta name="description" content="품사부터 특수 구문까지 {n_areas}단원 · 주제 {n_items}개와 토익 포인트">\n<link rel="icon" href="data:,">\n<script>document.documentElement.classList.add(\'js\')</script>\n<style>')
w(CSS)
w('</style>\n<link rel="stylesheet" href="assets/sidebar.css">\n</head>\n<body>\n<div class="window">\n')
w('  <header class="titlebar">\n    <h1 class="cr">영문법</h1>\n')
w(f'    <span class="count">연결된 자료 {n_linked} / {n_items}</span>\n')

# 묶음 탭
span = lambda s: f'{s["areas"][0]["no"]}~{s["areas"][-1]["no"]}단원'
w('    <div class="tabs" role="tablist" aria-label="묶음">\n')
for si, s in enumerate(DATA):
    sid = s['id']
    w(f'      <button type="button" class="tab cr" role="tab" id="t-{sid}" data-id="{sid}" aria-controls="p-{sid}" aria-selected="{"true" if si == 0 else "false"}" style="--accent:{s["accent"]}">{e(s["name"])} <span class="n">{span(s)}</span></button>\n')
w('    </div>\n  </header>\n')

w('  <main>\n')
STAR = '<svg viewBox="0 0 16 16" class="{}"><path d="M8 1.6l1.9 4 4.4.6-3.2 3 .8 4.4L8 11.5l-3.9 2.1.8-4.4-3.2-3 4.4-.6z"/></svg>'
toc = []
for s in DATA:
    sid = s['id']
    total = sum(len(a['items']) for a in s['areas'])
    t_s = {'id': sid, 'name': s['name'], 'accent': s['accent'], 'tint': s['tint'], 'areas': []}
    w(f'    <section class="panel" id="p-{sid}" role="tabpanel" aria-labelledby="t-{sid}" style="--accent:{s["accent"]};--tint:{s["tint"]}">\n')
    w(f'      <div class="subject-head"><span class="big cr">{span(s)}</span><h2 class="cr">{e(s["name"])}</h2><span class="meta">{len(s["areas"])}개 단원 · 주제 {total}개</span></div>\n')
    for a in s['areas']:
        u = a['no']
        t_a = {'no': u, 'name': a['name'], 'items': []}
        w(f'      <section class="area" id="u-{u}">\n')
        filled = sum(1 for ii in range(1, len(a['items']) + 1) if note_href(sid, u, ii))
        aname = f'<a href="{area_rel(sid, u)}">{e(a["name"])}</a>' if filled else e(a['name'])
        tagline = f'<span class="tagline">{e(a["sub"])}</span>' if a.get('sub') else ''
        w(f'        <div class="area-head"><span class="no cr">{u}단원</span><h3 class="cr">{aname}</h3>{tagline}<span class="cnt">노트 {filled} / {len(a["items"])}</span></div>\n')
        if a.get('desc'):
            w(f'        <p class="area-desc">{e(a["desc"])}</p>\n')
        w('        <ol class="rows">\n')
        for ii, it in enumerate(a['items'], 1):
            href = note_href(sid, u, ii)
            t_a['items'].append({'t': it['t'], 'note': bool(href)})
            top = it['star'] == 5
            name = f'<a class="name" href="{href}">{e(it["t"])}</a>' if href else f'<span class="name">{e(it["t"])}</span>'
            lc = '<span class="lc" title="듣기(Part 1·2)에서 주로 중요">LC</span>' if it.get('lc') else ''
            stars = f'<span class="stars" role="img" aria-label="중요도 {it["star"]} / 5">' + ''.join(STAR.format('on' if k < it['star'] else 'off') for k in range(5)) + '</span>'
            w(f'          <li class="item{" top" if top else ""}" id="i-{u}-{ii}"><span class="no cr">{u}.{ii}</span><span class="what">{name}{lc}</span>{stars}</li>\n')
        w('        </ol>\n      </section>\n')
        t_s['areas'].append(t_a)
    w('    </section>\n')
    toc.append(t_s)
w('    <p class="notice tip">★5 주제 10개는 1·2·6·9·10·13단원에 몰려 있어요. 시간이 부족하면 ★1~2 주제는 개념만 훑고, ★4~5 주제는 문제를 풀어 보며 익히세요. 문법은 아니지만 Part 5에서는 보기가 모두 같은 품사인 어휘 문제의 비중도 커서, 토익 빈출 단어와 짝 표현(collocation)도 함께 공부하면 좋아요.</p>\n')
w('  </main>\n</div>\n<script>')
w(JS)
w('</script>\n<!-- 왼쪽 고정 목차: assets/toc.js(이 생성기가 만듦) + assets/sidebar.js -->\n<script src="assets/toc.js"></script>\n<script src="assets/sidebar.js" data-root=""></script>\n')
w('<!-- 수정 요청 메모(피드백 모드): 주소 끝에 ?memo=1 일 때만 켜짐. docs/feedback-mode.md -->\n<script src="tools/memo.js" defer></script>\n</body>\n</html>\n')

with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write(''.join(out))
os.makedirs(os.path.join(SITE, 'assets'), exist_ok=True)
with open(os.path.join(SITE, 'assets', 'toc.js'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('// 왼쪽 고정 목차 데이터 — scripts/gen_index.py 가 만든다 (npm run index). 손으로 고치지 않는다\n')
    f.write('window.CT_TOC = ' + json.dumps(toc, ensure_ascii=False) + ';\n')
print(n_areas, n_items)
