#!/usr/bin/env python3
"""휴대폰 뷰어용 HTML 용량 줄이기.  사용: python shrink.py 맹자집주_*.html

1) 큰 JSON 데이터(필기 획·위치)를 deflate+base64 로 넣고, 열 때 JS 로 푼다 (무손실)
2) 획 path 는 상대좌표로 바꾼다 (모양 동일)
3) 페이지 이미지(WebP)는 목표 크기에 맞을 때까지 한 단계씩 낮춰 다시 저장한다
"""
import base64, io, json, re, sys, zlib
from multiprocessing import Pool
from PIL import Image

TARGET = 19.0 * 1048576          # 파일당 목표 (바이트)
LADDER = [(1.0, 55), (0.85, 55), (0.85, 45), (0.75, 55), (0.75, 45), (0.7, 40)]  # (축소율, 품질)
MARK = '/*shrunk*/'

INFLATE = MARK + r"""function __I(B,n){const s=atob(B),out=new Uint8Array(n);let p=0,o=0,bb=0,bc=0;
const bits=k=>{while(bc<k){bb|=s.charCodeAt(p++)<<bc;bc+=8}const v=bb&((1<<k)-1);bb>>>=k;bc-=k;return v};
const build=L=>{let m=1;for(const l of L)if(l>m)m=l;const T=new Int32Array(1<<m),C=new Array(m+1).fill(0),N=[0];
for(const l of L)if(l)C[l]++;let c=0;for(let i=1;i<=m;i++){c=(c+C[i-1])<<1;N[i]=c}
L.forEach((l,y)=>{if(!l)return;let code=N[l]++,r=0;for(let i=0;i<l;i++){r=r<<1|(code&1);code>>=1}
for(let j=r;j<1<<m;j+=1<<l)T[j]=y<<4|l});return[T,m]};
const dec=([T,m])=>{while(bc<m&&p<s.length){bb|=s.charCodeAt(p++)<<bc;bc+=8}const e=T[bb&((1<<m)-1)];bb>>>=e&15;bc-=e&15;return e>>4};
const LB=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],
DB=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],
ORD=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
let fin=0;while(!fin){fin=bits(1);const t=bits(2);
if(t===0){p-=bc>>3;bb=bc=0;let len=s.charCodeAt(p)|s.charCodeAt(p+1)<<8;p+=4;while(len--)out[o++]=s.charCodeAt(p++);continue}
let lit,dst;
if(t===1){const L=[];for(let i=0;i<288;i++)L[i]=i<144?8:i<256?9:i<280?7:8;lit=build(L);dst=build(new Array(30).fill(5))}
else{const hl=bits(5)+257,hd=bits(5)+1,hc=bits(4)+4,c=new Array(19).fill(0);for(let i=0;i<hc;i++)c[ORD[i]]=bits(3);
const ct=build(c),L=[];while(L.length<hl+hd){let y=dec(ct);if(y<16)L.push(y);else{let v=0,r;
if(y===16){v=L[L.length-1];r=3+bits(2)}else if(y===17)r=3+bits(3);else r=11+bits(7);while(r--)L.push(v)}}
lit=build(L.slice(0,hl));dst=build(L.slice(hl))}
for(;;){let y=dec(lit);if(y<256){out[o++]=y;continue}if(y===256)break;y-=257;
const len=LB[y]+bits(y<8||y===28?0:(y>>2)-1),d=dec(dst),dist=DB[d]+bits(d<4?0:(d>>1)-1);
for(let i=0;i<len;i++,o++)out[o]=out[o-dist]}}
if(o!==n)throw new Error('inflate');return new TextDecoder().decode(out)}"""

TOK = re.compile(r'[MLHVQZ]|-?\d+')
PATH = re.compile(r'M[MLHVQZ0-9 \-]*$')


def relative(d):
    """절대좌표 path(M L H V Q Z, 정수) -> 상대좌표. 해석할 수 없으면 원문 유지."""
    if re.sub(r'[MLHVQZ0-9 \-]', '', d):
        return d
    t = TOK.findall(d)
    i = x = y = sx = sy = 0
    out, prev, cmd = [], '', ''
    need = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'Q': 4, 'Z': 0}
    while i < len(t):
        if t[i] in need:
            cmd = t[i]
            i += 1
        elif cmd == 'M':
            cmd = 'L'
        n = need[cmd]
        a = [int(v) for v in t[i:i + n]]
        i += n
        if cmd == 'Z':
            letter, nums, x, y = 'z', [], sx, sy
        elif cmd == 'H':
            letter, nums, x = 'h', [a[0] - x], a[0]
        elif cmd == 'V':
            letter, nums, y = 'v', [a[0] - y], a[0]
        else:
            letter = cmd.lower()
            nums = [v - (x if k % 2 == 0 else y) for k, v in enumerate(a)]
            x, y = a[-2], a[-1]
            if cmd == 'M':
                sx, sy = x, y
        implicit = (letter == prev and letter not in 'mz') or (prev == 'm' and letter == 'l')
        s = '' if implicit else letter
        for k, v in enumerate(nums):
            if v >= 0 and (k or implicit):
                s += ' '
            s += str(v)
        out.append(s)
        prev = letter
    return ''.join(out)


def walk(o):
    if isinstance(o, str):
        return relative(o) if PATH.match(o) else o
    if isinstance(o, list):
        return [walk(v) for v in o]
    if isinstance(o, dict):
        return {k: walk(v) for k, v in o.items()}
    return o


def pack(text):
    raw = text.encode()
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    z = c.compress(raw) + c.flush()
    return 'JSON.parse(__I("%s",%d))' % (base64.b64encode(z).decode(), len(raw))


def pack_data(html):
    dec = json.JSONDecoder()
    parts, last = [], 0
    for m in re.finditer(r'(?:\bconst |,)([A-Za-z_]\w*)=(?=[\[{])', html):
        start = m.end()
        if start < last or m.group(1) == 'P':       # P 는 이미지라 압축 이득이 없다
            continue
        try:
            obj, end = dec.raw_decode(html, start)
        except ValueError:
            continue
        if end - start < 100_000:
            continue
        body = json.dumps(walk(obj), ensure_ascii=False, separators=(',', ':'))
        parts += [html[last:start], pack(body)]
        last = end
        print('    %s %.1fMB -> %.1fMB' % (m.group(1), (end - start) / 1048576, len(parts[-1]) / 1048576))
    parts.append(html[last:])
    return ''.join(parts)


IMG = re.compile(r'UklGR[A-Za-z0-9+/=]{1000,}')


def reencode(args):
    b64, scale, q = args
    im = Image.open(io.BytesIO(base64.b64decode(b64))).convert('RGB')
    if scale != 1:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'WEBP', quality=q, method=4)
    new = base64.b64encode(buf.getvalue()).decode()
    return new if len(new) < len(b64) else b64


def shrink(path, pool):
    html = open(path, encoding='utf-8', newline='').read()
    size = len(html.encode())
    if MARK in html or size <= TARGET:
        print(path, 'skip %.1fMB' % (size / 1048576))
        return
    print(path)
    html = pack_data(html)
    i = html.index('<script')
    html = html[:i] + '<script>' + INFLATE + '</script>\n' + html[i:]
    imgs = IMG.findall(html)
    rest = len(html.encode()) - sum(map(len, imgs))
    for scale, q in LADDER:                          # 항상 원본에서 다시 만들어 열화가 겹치지 않게 한다
        new = pool.map(reencode, [(b, scale, q) for b in imgs])
        total = rest + sum(map(len, new))
        if total <= TARGET:
            break
    it = iter(new)
    html = IMG.sub(lambda m: next(it), html)
    open(path, 'w', encoding='utf-8', newline='').write(html)
    print('  %.1fMB -> %.1fMB  (image scale %s, q %s)%s' % (size / 1048576, total / 1048576, scale, q,
          '' if total <= TARGET else '  !! 목표 초과'))


if __name__ == '__main__':
    with Pool() as pool:
        for p in sys.argv[1:]:
            shrink(p, pool)
