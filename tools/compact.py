#!/usr/bin/env python3
"""메뉴를 2줄(6칸) + '더보기' 로 줄이고 글씨를 키운다.  사용: python compact.py 맹자집주_*.html"""
import sys

JS = """<script id="compact">
// 기본 6칸만 보이고 나머지는 '더보기'. 버튼을 옮기려면 MAIN 의 id 를 바꾼다
(()=>{const bar=document.getElementById('bar'),body=document.body,MAIN=['next','sel','prev','chap','fit'];
const more=document.createElement('button');more.className='t main';more.id='more';bar.appendChild(more);
MAIN.forEach((id,i)=>{const e=document.getElementById(id);if(e){e.classList.add('main');e.style.order=i+1}});
more.style.order=MAIN.length+1;
const ch=document.getElementById('chap');if(ch)ch.options[0].text='장 이동';
[...bar.querySelectorAll('.t:not(.main)')].forEach(e=>e.style.order=10);
const css=document.createElement('style');css.textContent=
'body #bar{grid-template-columns:repeat(3,1fr)!important}body #bar #chap,body #bar #fsel{grid-column:auto}'+
'body #bar .t{height:48px;font-size:17px;display:none}'+
'body #bar .t.main,body #bar.open .t{display:block}'+
'@media (orientation:landscape){body #bar{grid-template-columns:repeat(6,1fr)!important}body #bar .t{height:40px;font-size:16px}}';
document.head.appendChild(css);
const set=o=>{bar.classList.toggle('open',o);more.textContent=o?'접기 ▲':'더보기 ▼'};
more.onclick=e=>{e.stopPropagation();set(!bar.classList.contains('open'))};
// 메뉴가 사라지면 다음에는 접힌 상태로 나온다
new MutationObserver(()=>{if(body.classList.contains('mh')&&bar.classList.contains('open'))set(false)}).observe(body,{attributes:true,attributeFilter:['class']});
set(false);dispatchEvent(new Event('resize'))})();
</script>
"""

for path in sys.argv[1:]:
    with open(path, 'r+b') as f:                 # 표시한 위치부터 고쳐 쓴다
        size = f.seek(0, 2)
        start = 0                              # 뒤에 큰 블록(jipju)이 있어 전체를 읽는다
        f.seek(start)
        tail = f.read()
        i = tail.rfind(b'</body>')
        if b'id="compact"' in tail or i < 0:
            print('skip', path)
            continue
        f.seek(start + i)
        f.write(JS.encode() + tail[i:])
        print('ok', path)
