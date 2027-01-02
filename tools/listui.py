#!/usr/bin/env python3
"""쪽·글꼴 목록을 휴대폰 기본 선택창 대신 메뉴와 같은 글꼴로 직접 그리고, 휴대폰·PC 버튼 크기를 맞춘다.  사용: python listui.py 맹자집주_*.html
pagelist.py 뒤에 적용한다. 다시 실행하면 새 내용으로 바꾼다."""
import sys

JS = """<script id="listui">
(()=>{const bar=document.getElementById('bar'),body=document.body;
const ids=['sel','fsel'].filter(id=>document.getElementById(id));if(!bar||!ids.length)return;
const css=document.createElement('style');css.textContent=
'#bar #sel,#bar #fsel{pointer-events:none}'+
'#lp{position:fixed;left:0;top:0;right:0;bottom:0;z-index:1000;background:rgba(0,0,0,.45);display:flex;align-items:center;justify-content:center}'+
'#lp>div{width:min(320px,86vw);max-height:80vh;overflow-y:auto;overscroll-behavior:contain;background:#fff;color:#222;border-radius:10px;padding:6px 0;-webkit-text-size-adjust:100%;text-size-adjust:100%}'+
'#lp h4{margin:0;padding:10px 14px 4px;font:bold 15px/1.4 inherit;font-family:inherit;color:#1f5fa8;border-top:1px solid #ddd}'+
'#lp button{display:block;width:100%;border:0;background:none;color:inherit;font-family:inherit;font-size:16px;line-height:1.4;text-align:left;padding:9px 24px}'+
'#lp button.on{background:#ffe9a8;font-weight:bold}'+
'body.night #lp>div{background:#222;color:#eee}body.night #lp h4{color:#9db4ff;border-color:#444}body.night #lp button.on{background:#3d3520}'+
// 휴대폰(손가락): 글자를 키운다
'@media (pointer:coarse){body #bar .t{height:30px;font-size:23px;line-height:1;padding:0;white-space:nowrap;letter-spacing:-.5px}body #bar #sel,body #bar #fsel{-webkit-appearance:none;appearance:none;text-align:center;text-align-last:center}#lp button{font-size:23px;padding-top:9px;padding-bottom:9px}#lp h4{font-size:23px}body #toast{font-size:23px}'+
'body #epan{font-size:23px;line-height:1.45;width:96%;max-height:84vh;overscroll-behavior:contain;overflow-wrap:anywhere}body #epan p,body #epan li,body #epan textarea,body #epan button,body #epan a{font-size:23px}}'+
// PC(마우스): 버튼 높이를 줄인다
'@media (hover:hover) and (pointer:fine){body #bar .t{height:32px;font-size:15px;padding-top:2px;padding-bottom:2px}#lp button{font-size:15px;padding-top:5px;padding-bottom:5px}}';
document.head.appendChild(css);dispatchEvent(new Event('resize'));
// 오류 표시·오류 목록·설명 창을 밀 때도 뒤쪽 쪽이 넘어가지 않게 한다
const pan=document.getElementById('epan');
if(pan)['touchstart','touchmove','touchend','touchcancel'].forEach(t=>pan.addEventListener(t,e=>e.stopPropagation(),{passive:true}));
let box=null;
const close=()=>{if(box){box.remove();box=null}};
// 메뉴가 사라지면 목록도 같이 닫는다
new MutationObserver(()=>{if(body.classList.contains('mh'))close()}).observe(body,{attributes:true,attributeFilter:['class']});
// 목록을 만지거나 넘기는 동안은 4초를 다시 센다
const again=()=>bar.dispatchEvent(new Event('keydown'));
const open=sel=>{close();
  box=document.createElement('div');box.id='lp';const list=document.createElement('div');box.appendChild(list);
  let cur=null;
  const item=o=>{const b=document.createElement('button');b.type='button';b.textContent=o.text;
    if(o.index===sel.selectedIndex){b.className='on';cur=b}
    b.onclick=()=>{close();sel.selectedIndex=o.index;sel.dispatchEvent(new Event('change'))};list.appendChild(b)};
  [...sel.children].forEach(c=>{if(c.tagName==='OPTGROUP'){const h=document.createElement('h4');h.textContent=c.label;list.appendChild(h);[...c.children].forEach(item)}else item(c)});
  box.onclick=e=>{e.stopPropagation();if(e.target===box)close()};
  body.appendChild(box);
  ['pointerdown','pointermove','touchstart','touchmove','wheel'].forEach(t=>box.addEventListener(t,again,{passive:true}));
  list.addEventListener('scroll',again,{passive:true});
  // 목록에서 미는 동작이 뒤쪽의 '메뉴 숨김·쪽 넘김·확대'로 전달되지 않게 한다
  ['touchstart','touchmove','touchend','touchcancel'].forEach(t=>box.addEventListener(t,e=>e.stopPropagation(),{passive:true}));
  if(cur)list.scrollTop=cur.offsetTop-list.offsetTop-list.clientHeight/2;
  list.scrollTop=Math.max(0,list.scrollTop)};
// 선택창은 터치를 받지 않게 하고, 그 자리를 누르면 직접 만든 목록을 연다
bar.addEventListener('click',e=>{const id=ids.find(i=>{const r=document.getElementById(i).getBoundingClientRect();
  return r.width&&e.clientX>=r.left&&e.clientX<=r.right&&e.clientY>=r.top&&e.clientY<=r.bottom});
  if(id&&e.target===bar){e.stopPropagation();open(document.getElementById(id))}});
addEventListener('keydown',e=>{if(e.key==='Escape')close()});
})();
</script>
"""

for path in sys.argv[1:]:
    with open(path, 'r+b') as f:                 # 표시한 위치부터 고쳐 쓴다
        size = f.seek(0, 2)
        start = 0                              # 뒤에 큰 블록(jipju)이 있어 전체를 읽는다
        f.seek(start)
        tail = f.read()
        a = tail.find(b'<script id="listui">')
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
