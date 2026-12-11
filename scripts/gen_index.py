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
  @font-face{font-family:'NEXON Lv2 Gothic';font-weight:400;src:url(fonts/NEXONLv2Gothic-Regular.subset.woff2) format('woff2');font-display:swap}
  body{margin:0;padding:24px 16px 48px;color:var(--ink);font-family:'NEXON Lv2 Gothic','Apple SD Gothic Neo','Malgun Gothic',sans-serif;font-weight:400;line-height:1.5;word-break:keep-all;overflow-wrap:break-word;
    background-color:var(--page);background-image:linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);background-size:28px 28px}
  a{color:inherit}
  :focus-visible{outline:3px solid var(--focus);outline-offset:2px}
  .cr{font-family:'CookieRun','Maplestory',sans-serif;font-weight:700}
  .window{max-width:1040px;margin:0 auto;background:var(--paper);border:4px solid var(--ink);border-radius:16px;box-shadow:8px 8px 0 rgba(75,59,107,.22)}
  /* 제목줄 */
  .titlebar{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;padding:16px 20px;border-bottom:4px solid var(--ink);border-radius:12px 12px 0 0;
    background:linear-gradient(90deg,#f9cade 0%,#d6c4f5 55%,#c4d8f7 100%)}
  .titlebar h1{margin:0;font-size:26px;line-height:1.2;white-space:nowrap}
  .titlebar .sub{font-size:15px}
  .count{margin-left:auto;padding:4px 12px;border:3px solid var(--ink);border-radius:9px;background:var(--paper);box-shadow:3px 3px 0 rgba(75,59,107,.25);font-size:14px;white-space:nowrap}
  /* 과목 탭 */
  .bar{display:flex;flex-wrap:wrap;align-items:center;gap:12px;padding:20px 20px 0}
  .tabs{display:flex;flex-wrap:wrap;gap:8px}
  .tab{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:8px 16px;border:3px solid var(--ink);border-radius:10px;background:var(--paper);box-shadow:3px 3px 0 rgba(75,59,107,.25);
    color:var(--ink);font-size:17px;line-height:1.2;cursor:pointer}
  .tab .n{font-family:'Maplestory',sans-serif;font-size:13px}
  .tab[aria-selected="true"]{background:var(--accent);transform:translate(2px,2px);box-shadow:1px 1px 0 rgba(75,59,107,.25)}
  /* 본문 */
  main{padding:20px 20px 32px}
  .notice{margin:0 0 20px;padding:12px 16px;border:3px solid var(--ink);border-radius:11px;background:var(--soft);font-size:15px;text-wrap:pretty}
  .panel[hidden]{display:none}
  .subject-head{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;padding:12px 16px;border:3px solid var(--ink);border-radius:12px;background:var(--accent);box-shadow:5px 5px 0 var(--sh)}
  .subject-head .big{font-size:28px;line-height:1}
  .subject-head h2{margin:0;font-size:26px;line-height:1.2}
  .subject-head .meta{margin-left:auto;font-size:15px}
  /* 단원 상자 + 표 (시안 D): 번호 | 주제 | 토익 포인트 */
  .area{margin-top:24px;border:3px solid var(--ink);border-radius:14px;background:var(--paper);box-shadow:5px 5px 0 var(--sh);overflow:hidden}
  .area-head{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;padding:12px 16px;border-bottom:3px solid var(--ink);background:var(--tint)}
  .area-head .no{font-size:18px}
  .area-head h3{margin:0;font-size:21px;line-height:1.3}
  .area-head h3 a{text-decoration:underline;text-decoration-color:var(--guide);text-decoration-thickness:2px;text-underline-offset:4px}
  .area-head .cnt{margin-left:auto;padding:4px 8px;border:2px solid var(--ink);border-radius:6px;background:#fff;font-size:13px;line-height:1;white-space:nowrap}
  .area-head .tagline{font-size:14px;color:var(--muted);text-wrap:pretty}
  .area-desc{margin:0;padding:12px 16px;border-bottom:2px dashed var(--guide);font-size:15px;text-wrap:pretty}
  .cols,.item{display:grid;grid-template-columns:64px minmax(0,1.15fr) minmax(0,1fr)}
  .cols{padding:8px 16px;border-bottom:2px solid var(--ink);background:var(--soft);font-size:14px;color:var(--muted)}
  .rows{list-style:none;margin:0;padding:0}
  .item{align-items:start;padding:14px 16px;scroll-margin-top:16px}
  .item:target{background:var(--tint)}
  .item > .no{padding-top:2px;font-size:15px;color:var(--muted)}
  .item .body{min-width:0;display:flex;flex-direction:column;gap:8px;padding-right:20px}
  .item .head{display:flex;align-items:flex-start;gap:12px}
  .item .name{flex:0 1 auto;min-width:0;font-family:'Maplestory',sans-serif;font-size:16px;font-weight:700;line-height:1.55;text-wrap:pretty;text-decoration:none}
  .item a.name{text-decoration:underline;text-decoration-color:var(--guide);text-decoration-thickness:2px;text-underline-offset:4px}
  .soon{flex:none;margin-left:auto;margin-top:2px;padding:4px 8px;border:2px dashed #8b7cb8;border-radius:6px;font-size:12px;line-height:1;color:var(--muted);white-space:nowrap}
  .tags{display:flex;flex-wrap:wrap;gap:6px;margin:0;padding:0;list-style:none}
  .tags li{padding:4px 8px;border:2px solid var(--accent);border-radius:6px;background:var(--tint);font-size:13px;line-height:1.3}
  /* 중요도 별: ★5 는 묶음 색으로 채우고 이름에 형광펜 */
  .tags li.star{letter-spacing:1px}
  .tags li.hot{background:var(--accent);border-color:var(--ink)}
  .item.top .name{background:linear-gradient(transparent 62%,var(--accent) 62%)}
  .notice.tip{margin:24px 0 0}
  .det{min-width:0;margin:0;padding:0 0 0 16px;list-style:none;border-left:2px dashed var(--guide);display:flex;flex-direction:column;gap:4px}
  .det li{font-size:15px;line-height:1.6;text-wrap:pretty}
  .det .none{font-size:15px;color:#8b7cb8}
  /* 마우스가 있는 기기에서만 — 휴대폰에서 누른 뒤 색이 남지 않게 */
  @media (hover:hover){
    .tab[aria-selected="false"]:hover{background:var(--soft)}
    .item a.name:hover,.area-head h3 a:hover{text-decoration-color:var(--ink)}
  }
  @media (max-width:640px){
    .cols{display:none}
    .item{grid-template-columns:44px minmax(0,1fr);row-gap:8px;padding:12px}
    .item > .no{font-size:13px}
    .item .body{padding-right:0}
    .det{grid-column:2;padding:8px 0 0 12px;border-left:0;border-top:2px dashed var(--guide)}
    .det.empty{display:none}
  }
  @media (max-width:520px){
    body{padding:12px 12px 32px}
    .titlebar h1{font-size:22px}
    .count{margin-left:0}
    .bar{padding:16px 12px 0}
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
w('  <header class="titlebar">\n    <h1 class="cr">영문법</h1>\n    <span class="sub">토익 대비 중학 영문법 공부 노트</span>\n')
w(f'    <span class="count">연결된 자료 {n_linked} / {n_items}</span>\n  </header>\n')

# 묶음 탭
span = lambda s: f'{s["areas"][0]["no"]}~{s["areas"][-1]["no"]}단원'
w('  <div class="bar">\n    <div class="tabs" role="tablist" aria-label="묶음">\n')
for si, s in enumerate(DATA):
    sid = s['id']
    w(f'      <button type="button" class="tab cr" role="tab" id="t-{sid}" data-id="{sid}" aria-controls="p-{sid}" aria-selected="{"true" if si == 0 else "false"}" style="--accent:{s["accent"]}">{e(s["name"])} <span class="n">{span(s)}</span></button>\n')
w('    </div>\n  </div>\n')

w('  <main>\n')
w(f'    <p class="notice">{n_areas}단원 · 주제 {n_items}개를 앞 단원을 알아야 다음 단원이 이해되는 순서로 놓았어요. 별은 토익 Part 5·6 출제 경향으로 붙인 중요도(공식 통계가 아니라 참고용), ‘LC’는 듣기 Part 1·2에서 주로 중요한 주제예요. 정리한 노트가 있는 단원·주제는 이름을 누르면 노트로 가고(한 단원이 한 페이지), 아직 없는 것은 ‘준비 중’이에요.</p>\n')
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
        filled = any(note_href(sid, u, ii) for ii in range(1, len(a['items']) + 1))
        aname = f'<a href="{area_rel(sid, u)}">{e(a["name"])}</a>' if filled else e(a['name'])
        tagline = f'<span class="tagline">{e(a["sub"])}</span>' if a.get('sub') else ''
        w(f'        <div class="area-head"><span class="no cr">{u}단원</span><h3 class="cr">{aname}</h3>{tagline}<span class="cnt">{len(a["items"])}개</span></div>\n')
        if a.get('desc'):
            w(f'        <p class="area-desc">{e(a["desc"])}</p>\n')
        w('        <div class="cols cr" aria-hidden="true"><span>번호</span><span>주제</span><span>토익 포인트</span></div>\n')
        w('        <ol class="rows">\n')
        for ii, it in enumerate(a['items'], 1):
            href = note_href(sid, u, ii)
            t_a['items'].append({'t': it['t'], 'note': bool(href)})
            top = it['star'] == 5
            w(f'          <li class="item{" top" if top else ""}" id="i-{u}-{ii}"><span class="no cr">{u}.{ii}</span><div class="body">\n')
            name = f'<a class="name" href="{href}">{e(it["t"])}</a>' if href else f'<span class="name">{e(it["t"])}</span>'
            soon = '' if href else '<span class="soon">준비 중</span>'
            w(f'            <div class="head">{name}{soon}</div>\n')
            stars = '★' * it['star'] + '☆' * (5 - it['star'])
            tags = f'<li class="star{" hot" if top else ""}" title="중요도 {it["star"]} / 5">{stars}</li>' + ('<li title="듣기(Part 1·2)에서 주로 중요">LC</li>' if it.get('lc') else '')
            w(f'            <ul class="tags" aria-label="중요도">{tags}</ul>\n')
            w('          </div>\n')
            if it['d']:
                w('          <ul class="det" aria-label="토익 포인트">' + ''.join(f'<li>{e(x)}</li>' for x in it['d']) + '</ul></li>\n')
            else:
                w('          <div class="det empty"><span class="none" aria-label="토익 포인트 없음">—</span></div></li>\n')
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
