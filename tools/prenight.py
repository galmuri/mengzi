#!/usr/bin/env python3
"""파일을 여는 동안 메뉴가 펼쳐져 보이거나, 야간 모드에서 밝은 화면이 번쩍이지 않게 한다.  사용: python prenight.py 맹자집주_*.html
nav.py 등이 적용되기 전까지만 쓰는 임시 스타일이다. 다시 실행하면 새 내용으로 바꾼다."""
import sys

JS = """<script id="prenight">
(function(){var h=document.documentElement,m=document.createElement('style'),on=false;
// 메뉴는 정리(접기·숨김)가 끝나기 전까지 감춘다
m.textContent='#bar{visibility:hidden!important;opacity:0!important;transition:none!important}';h.appendChild(m);
document.addEventListener('DOMContentLoaded',function(){m.parentNode.removeChild(m)});
try{on=localStorage.getItem('mengzi-night')==='1'}catch(e){}
if(!on)return;var s=document.createElement('style');h.style.colorScheme='dark';
s.textContent='html,body,#view{background:#111!important}#page{filter:invert(.88) hue-rotate(180deg)}'+
'#bar{background:#222!important;color:#eee!important;border-color:#555!important}#bar .t{background:#333!important;color:#eee!important;border-color:#666!important}';
h.appendChild(s);
// 이 시점에는 모든 스크립트가 끝나 body.night 가 적용돼 있다
document.addEventListener('DOMContentLoaded',function(){s.parentNode.removeChild(s);h.style.colorScheme=''})})();
</script>
"""
MARK = b'<meta charset="utf-8">\n'

for path in sys.argv[1:]:
    with open(path, 'rb') as f:
        s = f.read()
    i = s.find(MARK, 0, 4096)
    if i < 0:
        print('skip', path)
        continue
    i += len(MARK)
    a = s.find(b'<script id="prenight">', 0, 8192)
    if a >= 0:                                   # 이전 판 제거
        b = s.index(b'</script>\n', a) + len(b'</script>\n')
        s = s[:a] + s[b:]
    with open(path, 'wb') as f:
        f.write(s[:i] + JS.encode() + s[i:])
    print('ok', path)
