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

slides = sorted(f[:-5] for f in os.listdir('site/slides') if f.endswith('.webp') and f[:-5] not in EXCLUDE_SLIDES)
content = R('src/content.html').replace('{{SLIDES}}', str(len(slides))) \
    .replace('{{SLIDELIST}}', ','.join(slides)).replace('{{SLIDE1}}', slides[0])

RESET = ('<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
         'html,body{height:100%}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n')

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
    body = content.replace('{{METER}}', meter).replace('{{SWITCH}}', switch)
    assert '{{' not in body, re.findall(r'\{\{\w+\}\}', body)
    page = head + body + R('src/%s.js.html' % kind) + R('src/deck.js.html')
    if TARGET == 'web':
        i = page.index('<div class="shell">')
        page = ('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
                '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
                '<meta name="robots" content="noindex,nofollow">\n' + RESET + page[:i] + '</head>\n<body>\n' + page[i:] + '\n</body>\n</html>\n')
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    open(out, 'w', encoding='utf-8').write(page)
    print(out, os.path.getsize(out) // 1024, 'KB')

if TARGET == 'web':
    make('normal', 'site/index.html', '실습 진행 0 / 15', 'game.html', '게임 버전으로 보기')
    make('game', 'site/game.html', 'LV.1  EXP 0/15', 'index.html', '일반 버전으로 보기')
else:
    make('normal', 'out/artifact-normal.html', '실습 진행 0 / 15', GAME_ARTIFACT, '게임 버전으로 보기')
    make('game', 'out/artifact-game.html', 'LV.1  EXP 0/15', NORMAL_ARTIFACT, '일반 버전으로 보기')
print('slides', len(slides), 'excluded', sorted(EXCLUDE_SLIDES))
