#!/usr/bin/env python3
"""권 HTML 메뉴 수정.  사용: python menu.py 맹자집주_*.html
- 장 바로가기 목록을 열면 현재 장이 선택 표시된다
- '위치' 버튼 제거 (메뉴는 상단 고정)
"""
import sys

OLD_CH = "cs.onclick=e=>e.stopPropagation();cs.onchange=()=>{if(cs.value!=='')go(+cs.value);cs.value=''};"
NEW_CH = """let last=0;
cs.onclick=e=>e.stopPropagation();cs.onchange=()=>{if(cs.value!==''){last=cs.selectedIndex;go(+cs.value)}cs.value=''};
// 목록을 열 때 현재 장을 선택 표시. 한 쪽에서 여러 장이 시작하면 직접 고른 장을 우선한다
const cur=()=>{let k=0;CH.forEach(([p],i)=>{if(p-1<=n)k=i+1});if(last&&CH[last-1][0]-1===n)k=last;cs.selectedIndex=k};
cs.onpointerdown=cs.onfocus=cur;cs.onblur=()=>{cs.selectedIndex=0};"""

EDITS = [
    ('장 선택 표시', OLD_CH, NEW_CH),
    ('위치 버튼', "pos.id='pos';bar.appendChild(pos);", "pos.id='pos';"),
    ('위치 고정', "try{where=localStorage.getItem('mengzibar2')||'t'}catch(e){}\n", ''),
]

for path in sys.argv[1:]:
    with open(path, encoding='utf-8', newline='') as f:
        s = f.read()
    done, changed = [], False
    for name, old, new in EDITS:
        if s.count(old) == 1 and not (new and new in s and old in new):
            s, changed = s.replace(old, new), True
            done.append(name)
    if changed:
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(s)
    print(path, ', '.join(done) or '변경 없음')
