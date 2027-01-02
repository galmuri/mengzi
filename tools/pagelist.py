#!/usr/bin/env python3
"""쪽 목록을 장별로 묶어 제목을 보여 주고, 장 이동 버튼을 숨기며, 처음에는 메뉴를 숨긴다. compact.py 뒤에 적용한다.  사용: python pagelist.py 맹자집주_*.html
다시 실행하면 새 내용으로 바꾼다."""
import sys

JS = """<script id="pagelist">
// 장 바로가기 목록(#chap)의 제목으로 쪽 목록(#sel)을 묶는다. 닫힌 상태의 표시는 그대로 'n / 총쪽'
(()=>{const sel=document.getElementById('sel'),ch=document.getElementById('chap');if(!sel||!ch)return;
const L=[...ch.options].slice(1).map(o=>({p:+o.value,t:o.text.replace(/\\s*\\(\\d+쪽\\)$/,'')})),now=sel.value;
let g=null;
[...sel.options].forEach((o,i)=>{const s=L.filter(c=>c.p===i);
  if(s.length){g=document.createElement('optgroup');g.label=s.map(c=>c.t).join(' · ');sel.appendChild(g)}
  (g||sel).appendChild(o)});
sel.value=now;
// 장 이동 버튼은 숨긴다 (목록 데이터로는 계속 쓴다)
const css=document.createElement('style');css.textContent=
'body #bar #chap{display:none!important}body #bar #fit{grid-column:span 2}'+
'@media (orientation:landscape){body #bar{grid-template-columns:repeat(5,1fr)!important}body #bar #fit{grid-column:auto}}';
document.head.appendChild(css);
// 처음 열 때는 메뉴를 숨긴다 (화면을 한 번 누르면 나온다)
document.body.classList.add('mh');dispatchEvent(new Event('resize'))})();
</script>
"""

for path in sys.argv[1:]:
    with open(path, 'r+b') as f:                 # 표시한 위치부터 고쳐 쓴다
        size = f.seek(0, 2)
        start = 0                              # 뒤에 큰 블록(jipju)이 있어 전체를 읽는다
        f.seek(start)
        tail = f.read()
        a = tail.find(b'<script id="pagelist">')
        if a >= 0:                               # 이전 판 제거
            b = tail.index(b'</script>\n', a) + len(b'</script>\n')
            tail = tail[:a] + tail[b:]
        i = tail.rfind(b'</body>')
        if i < 0:
            print('skip', path)
            continue
        f.seek(start)
        f.write(tail[:i] + JS.encode() + tail[i:])
        f.truncate()
        print('ok', path)
