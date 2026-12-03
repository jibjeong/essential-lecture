#!/usr/bin/env python3
"""Essential 강의록 사이트 빌드.

  python3 build.py            웹 배포용: site/index.html(일반판), site/game.html(게임판)
  python3 build.py artifact   claude.ai 아티팩트용: out/artifact-normal.html, out/artifact-game.html

내용은 src/content.html 하나만 고치면 두 버전에 함께 반영된다.
"""
import base64, os, re, sys

EXCLUDE_SLIDES = {'063'}   # 공개 사이트에서 뺄 슬라이드 번호(세 자리). 063은 실제 EMR 화면.
GAME_ARTIFACT = 'https://claude.ai/artifact/TWk449kz15CpxSZkezJfh9'
NORMAL_ARTIFACT = open('src/normal.url').read().strip()
TARGET = sys.argv[1] if len(sys.argv) > 1 else 'web'
R = lambda p: open(p, encoding='utf-8').read()

import hashlib
slides = sorted(f[:-5] for f in os.listdir('site/slides') if f.endswith('.webp') and f[:-5] not in EXCLUDE_SLIDES)
content = R('src/content.html').replace('{{SLIDES}}', str(len(slides))) \
    .replace('{{SLIDELIST}}', ','.join(slides)).replace('{{SLIDE1}}', slides[0])

FILES = ['Adjusted_TVR_Survival_Data_Final.xlsx', 'GPT_sample.xlsx', 'sankey.xlsx', 'NanumGothic.ttf',
         'GLP1_AMI_연구계획서_v1.0.docx', 'GLP1_MI_RCT_data.xlsx', 'GLP1_MI_RCT_EDA.xlsx', 'PCI_MACE_LR_data.xlsx']
NOTION = 'https://app.notion.com/p/329eb21fb59180868d7de64b49670fe0'
if TARGET == 'web':
    from urllib.parse import quote
    for f in FILES + ['practice-data.zip']:
        assert os.path.exists('site/files/' + f), f
    intro = '아래 버튼을 누르면 전체가 한 번에 받아집니다. ZIP 파일에서 오류가 나면 파일을 하나씩 눌러 받으세요.'
    files = ('      <p><a class="dl" href="files/practice-data.zip" download="실습용데이터.zip">실습용데이터.zip 한 번에 받기</a></p>\n      <ul class="files">\n'
             + ''.join('        <li><a href="files/%s" download>%s</a></li>\n' % (quote(f), f) for f in FILES) + '      </ul>')
else:
    intro = '파일은 노션 원본 페이지에 첨부되어 있습니다.'
    files = ('      <p><a href="%s">노션 원본 페이지에서 샘플 데이터 받기</a></p>\n      <ul class="files">\n' % NOTION
             + ''.join('        <li>%s</li>\n' % f for f in FILES) + '      </ul>')
content = content.replace('{{FILES_INTRO}}', intro).replace('{{FILES}}', files)
# 바깥 사이트로 나가는 링크는 새 창(탭)으로 열어 강의록 화면이 유지되게 한다.
content = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', content)

# 방문 통계(GoatCounter). 쿠키를 쓰지 않는다. 통계 화면: https://essential-lecture.goatcounter.com/
COUNTER = '<script data-goatcounter="https://essential-lecture.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
# 목차 아래에 누적 방문 수를 표시한다. 숫자를 못 받아 오면 아무것도 표시하지 않는다.
COUNTER += """
<script>
(function(){
  var el=document.getElementById('gc-visits');if(!el||!window.fetch)return;
  fetch('https://essential-lecture.goatcounter.com/counter/TOTAL.json')
    .then(function(r){if(!r.ok)throw 0;return r.json()})
    .then(function(d){
      if(d.count_unique!=null&&d.count!=null)el.textContent='방문자 '+d.count_unique+' · 조회 '+d.count;
      else if(d.count!=null)el.textContent='방문 '+d.count;
    })
    .catch(function(){});
})();
</script>"""

RESET = ('<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
         'html,body{height:100%}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n')

# 슬라이드 이미지가 바뀌면 주소 뒤의 값이 달라져서, 브라우저가 예전 이미지를 다시 쓰지 않는다.
_h = hashlib.md5()
for _s in slides:
    _h.update(open('site/slides/%s.webp' % _s, 'rb').read())
SLIDE_VER = _h.hexdigest()[:8]
content = content.replace('.webp" alt="슬라이드 1"', '.webp?v=%s" alt="슬라이드 1"' % SLIDE_VER)

def fonts():
    out = ''
    for name in ('Galmuri11', 'Galmuri14'):
        if TARGET == 'web':
            src = 'url(fonts/%s.woff2)' % name
        else:
            src = 'url(data:font/woff2;base64,%s)' % base64.b64encode(open('site/fonts/%s.woff2' % name, 'rb').read()).decode()
        out += "@font-face{font-family:'%s';src:%s format('woff2');font-display:swap}\n" % (name, src)
    return out

def make(kind, out, meter, other_url, other_label):
    head = R('src/%s.head.html' % kind).replace('</style>', R('src/deck.%s.css' % kind) + '</style>')
    head = head.replace('/*FONTS*/', fonts(), 1)
    switch = '<a class="switch" href="%s">%s</a>' % (other_url, other_label)
    if TARGET == 'web':
        switch += '\n  <div id="gc-visits" style="font-size:.78rem;opacity:.72;text-align:center;margin-top:-.45rem"></div>'
    body = content.replace('{{METER}}', meter).replace('{{SWITCH}}', switch)
    assert '{{' not in body, re.findall(r'\{\{\w+\}\}', body)
    page = head + body + R('src/%s.js.html' % kind) + R('src/deck.js.html').replace("+'.webp'}", "+'.webp?v=%s'}" % SLIDE_VER)
    if TARGET == 'web':
        i = page.index('<div class="shell">')
        page = ('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
                '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
                '<meta name="robots" content="noindex,nofollow">\n' + RESET + page[:i] + '</head>\n<body>\n' + page[i:] + '\n' + COUNTER + '\n</body>\n</html>\n')
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    open(out, 'w', encoding='utf-8').write(page)
    print(out, os.path.getsize(out) // 1024, 'KB')

if TARGET == 'web':
    make('normal', 'site/index.html', '실습 진행 0 / 17', 'game.html', '게임 버전으로 보기')
    make('game', 'site/game.html', 'LV.1  EXP 0/17', 'index.html', '일반 버전으로 보기')
else:
    make('normal', 'out/artifact-normal.html', '실습 진행 0 / 17', GAME_ARTIFACT, '게임 버전으로 보기')
    make('game', 'out/artifact-game.html', 'LV.1  EXP 0/17', NORMAL_ARTIFACT, '일반 버전으로 보기')
print('slides', len(slides), 'excluded', sorted(EXCLUDE_SLIDES))
