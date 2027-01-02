#!/usr/bin/env python3
"""오래된 브라우저에서 열거나 스크립트가 실패하면 안내를 띄운다.  사용: python compat.py 맹자집주_*.html"""
import sys

# 옛 브라우저에서도 실행돼야 하므로 ES5 문법만 쓴다
JS = """<script id="compat">
(function(){var shown=false;
function show(){if(shown)return;if(!document.body){document.addEventListener('DOMContentLoaded',show);return}shown=true;
var d=document.createElement('div');d.id='compatmsg';
d.textContent='이 브라우저에서는 일부 기능이 동작하지 않을 수 있습니다. Chrome·삼성 인터넷·Safari를 최신 버전으로 업데이트해 주세요. (누르면 닫힘)';
d.style.cssText='position:fixed;left:8px;right:8px;bottom:8px;z-index:2147483647;padding:12px;background:#fff3c4;color:#222;border:1px solid #b08900;border-radius:8px;font:15px/1.5 sans-serif';
d.onclick=function(){d.parentNode.removeChild(d)};document.body.appendChild(d)}
// 이 파일의 스크립트에서 난 오류만 본다 (브라우저 확장 프로그램의 오류는 무시)
window.addEventListener('error',function(e){if(e.filename&&e.filename.split('#')[0]===location.href.split('#')[0])show()});
if(!window.TextDecoder||!window.MutationObserver||!Element.prototype.replaceChildren)show();
})();
</script>
"""

for path in sys.argv[1:]:
    with open(path, 'rb') as f:
        s = f.read()
    i = s.find(b'<script')                       # 다른 스크립트보다 먼저 실행한다
    if b'<script id="compat">' in s or i < 0:
        print('skip', path)
        continue
    with open(path, 'wb') as f:
        f.write(s[:i] + JS.encode() + s[i:])
    print('ok', path)
