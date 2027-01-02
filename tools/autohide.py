#!/usr/bin/env python3
"""권 HTML 끝에 '메뉴 자동 숨김' 스크립트를 넣는다.  사용: python autohide.py 맹자집주_*.html"""
import sys

DELAY_MS = 4000
JS = """<script id="autohide">
// 메뉴는 %d초 동안 조작이 없으면 자동으로 숨긴다. 빈 곳을 톡 치면 다시 나온다
(()=>{const body=document.body,bar=document.getElementById('bar');let t=0,was=body.classList.contains('mh');
const busy=()=>{const a=document.activeElement;return (a&&a.tagName==='SELECT'&&bar.contains(a))||(matchMedia('(hover:hover)').matches&&bar.matches(':hover'))};
const arm=()=>{clearTimeout(t);if(!body.classList.contains('mh'))t=setTimeout(()=>busy()?arm():body.classList.add('mh'),%d)};
new MutationObserver(()=>{const h=body.classList.contains('mh');if(h!==was){was=h;arm()}}).observe(body,{attributes:true,attributeFilter:['class']});
bar.addEventListener('pointerdown',arm,true);bar.addEventListener('keydown',arm,true);
bar.addEventListener('change',e=>{e.target.blur();arm()});
arm()})();
</script>
""" % (DELAY_MS // 1000, DELAY_MS)

for path in sys.argv[1:]:
    with open(path, 'r+b') as f:                 # 표시한 위치부터 고쳐 쓴다
        size = f.seek(0, 2)
        start = 0                              # 뒤에 큰 블록(jipju)이 있어 전체를 읽는다
        f.seek(start)
        tail = f.read()
        i = tail.rfind(b'</body>')
        if b'id="autohide"' in tail or i < 0:
            print('skip', path)
            continue
        f.seek(start + i)
        f.write(JS.encode() + tail[i:])
        print('ok', path)
