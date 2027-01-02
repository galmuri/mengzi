#!/usr/bin/env python3
"""권 HTML 에 이어 읽기 저장과 야간 모드를 넣는다.  사용: python nav.py 맹자집주_*.html
compact.py 를 먼저 적용해야 한다 (버튼이 '더보기' 안에 들어간다). 다시 실행하면 새 내용으로 바꾼다."""
import sys

JS = """<script id="nav">
(()=>{
const bar=document.getElementById('bar'),body=document.body;
const m=document.title.match(/_(\\d{3})_/),V=m?m[1]:'';

// 야간 모드
const css=document.createElement('style');css.textContent=
'body.night,body.night #view{background:#111!important}body.night #page{filter:invert(.88) hue-rotate(180deg)}'+
'body.night #bar,body.night #pop{background:#222;color:#eee;border-color:#555}body.night #bar .t{background:#333;color:#eee;border-color:#666}'+
'body.night #pop span{color:#9db4ff}body.night #pop p.r{color:#e59ad9}body.night #pop p.u{color:#aaa}'+
// 팝업의 서체 모양(SVG)과 작은 글씨
'body.night #pop .sf,body.night #pop p.u{border-color:#444}body.night #pop .sf div,body.night #pop .sc{color:#aaa}'+
'body.night #pop .sf svg{fill:#eee;border-color:#555}body.night #pop .sf em{color:#e59ad9}'+
// 단어장, 복습 막대, 오류 목록
'body.night #epan a{color:#9db4ff}'+
'body.night #book,body.night #epan,body.night #rv{background:#222;color:#eee;border-color:#555}'+
'body.night #book header,body.night .io,body.night .w{border-color:#444}body.night .w.cur{background:#3d3520}'+
'body.night .w .m em{color:#9db4ff}body.night .w .m small{color:#aaa}'+
'body.night #book .t,body.night #rv .t,body.night #epan button,body.night .star,body.night #book textarea,body.night #epan textarea{background:#333;color:#eee;border-color:#666}'+
'body.night .star[aria-pressed=true]{background:#3d3520;color:#ffc23d;border-color:#ffc23d}';
document.head.appendChild(css);
const night=document.createElement('button');night.className='t';night.id='night';night.style.order=11;bar.appendChild(night);
function setNight(on){body.classList.toggle('night',on);night.textContent=on?'주간 모드':'야간 모드';try{localStorage.setItem('mengzi-night',on?'1':'0')}catch(e){}}
night.onclick=e=>{e.stopPropagation();setNight(!body.classList.contains('night'))};
let saved='0';try{saved=localStorage.getItem('mengzi-night')}catch(e){}
setNight(saved==='1');

// 이어 읽기: 첫 화면에서 쓸 마지막 위치
const remember=()=>{if(V)try{localStorage.setItem('mengzi-last',JSON.stringify({v:V,p:n+1}))}catch(e){}};
const turn=go;go=i=>{turn(i);remember()};
remember();
})();
</script>
"""

for path in sys.argv[1:]:
    with open(path, 'r+b') as f:                 # 표시한 위치부터 고쳐 쓴다
        size = f.seek(0, 2)
        start = 0                              # 뒤에 큰 블록(jipju)이 있어 전체를 읽는다
        f.seek(start)
        tail = f.read()
        a = tail.find(b'<script id="nav">')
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
