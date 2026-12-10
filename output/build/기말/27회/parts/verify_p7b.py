# -*- coding: utf-8 -*-
# 27회 서답형2 (D47 후보_순위 3·4, 답만 3단계) 검증 1판 · author='claude'
# 정답 · 꼭짓점 전수(격자) · 원문 D47 직접 풀이 · 오답 경로 · 우회로 · 조건 빼 보기 · 형식
import sympy as sp, os, sys, re
x, r, a0 = sp.symbols('x r a0', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S2['body']; subs = [q for q, _ in S2['subs']]
txt = bd + ''.join(subs)
assert r"최고차항의 계수는 \(-1\)이고, 함수 \(f(x)\)는 \(x=1\)에서 극솟값 \(2\)를 갖는다" in bd
assert r"함수 \(f'(x)\)의 닫힌구간 \([t-2,\ t+2]\)에서의 최댓값을 \(g(t)\)" in bd
assert r"\(1\le t\le3\)인 모든 실수 \(t\)에 대하여 \(g(t)\)의 값은 상수 \(k\)로 일정하다" in bd
assert r"\(x=3\)에서 극댓값" in subs[0] and r"\(g(7)\)" in subs[0]
assert '극댓값의 최댓값' in subs[1]
assert r"\(g(t)=k\)" in subs[2] and r"\(t\)의 최댓값" in subs[2]


def fam(rv, lead=-1, xm=1, ym=2):
    """최고차항 lead, x=xm에서 f'=0, f(xm)=ym인 삼차: f' = 3*lead*(x-xm)(x-rv)"""
    fp = 3 * lead * (x - xm) * (x - rv)
    return sp.integrate(fp, (x, xm, x)) + ym, fp


def gmax(fp, a, b, mode=max):
    """닫힌구간 [a,b]에서 이차함수 fp의 최댓값(mode=min이면 최솟값): 끝점 + 구간 안 꼭짓점"""
    v = sp.solve(sp.diff(fp, x), x)
    c = [fp.subs(x, a), fp.subs(x, b)] + [fp.subs(x, q) for q in v if a <= q <= b]
    return mode(c)


def is_locmin(f, at):
    fp = sp.diff(f, x)
    return fp.subs(x, at) == 0 and fp.subs(x, at - R(1, 100)) < 0 and fp.subs(x, at + R(1, 100)) > 0


# ---- 함수 꼴 전수: f'(1)=0, x=1 극소 ⇔ r>1
for rv in [R(i, 4) for i in range(-12, 30)]:
    f_, _ = fam(rv)
    assert is_locmin(f_, 1) == (rv > 1), rv

def const_on(fp, lo=1, hi=3, n=40):
    vals = {gmax(fp, lo + R(i * (hi - lo), n) - 2, lo + R(i * (hi - lo), n) + 2) for i in range(n + 1)}
    return len(vals) == 1


# (1) x=3에서 극대 → r=3
f1, fp1 = fam(3)
assert is_locmin(f1, 1) and sp.diff(f1, x).subs(x, 3) == 0 and sp.diff(f1, x).subs(x, R(29, 10)) > 0 > sp.diff(f1, x).subs(x, R(31, 10))
assert const_on(fp1)                                       # r=3도 본문 조건(일정)을 만족
A1 = gmax(fp1, 5, 9); assert A1 == -24 == fp1.subs(x, 5)
print('S2 (1) OK: g(7)=f\'(5)=-24, r=3은 본문 조건 만족')


# (2) 꼭짓점 p=(1+r)/2. 허용되는 r 전수(격자)
grid = [R(i, 8) for i in range(9, 8 * 9)]     # r in (1, 9)
ok = [rv for rv in grid if const_on(fam(rv)[1])]
assert ok == [rv for rv in grid if rv <= 5], (ok[:3], ok[-3:])
lmax = sp.expand(fam(r)[0].subs(x, r)); assert sp.expand(lmax - (2 + (r - 1)**3 / 2)) == 0
vals = {rv: lmax.subs(r, rv) for rv in ok}
A2 = max(vals.values()); assert A2 == 34 and [rv for rv in ok if vals[rv] == A2] == [5]
fmax, fpmax = fam(5)
assert sp.expand(fmax) == -x**3 + 9 * x**2 - 15 * x + 9 and fmax.subs(x, 5) == 34
print('S2 (2) OK: 허용 1<r<=5 (꼭짓점 1<p<=3), 극댓값 2+(r-1)^3/2, 최댓값 34 (r=5)')

# (3)
g2 = gmax(fpmax, -1, 3); assert g2 == 12 and const_on(fpmax)   # k
ts = [R(i, 8) for i in range(-40, 80)]
hit = [tv for tv in ts if gmax(fpmax, tv - 2, tv + 2) == g2]
assert hit == [tv for tv in ts if 1 <= tv <= 5]
A3 = max(hit); assert A3 == 5
print('S2 (3) OK: g(t)=12 ⇔ 1<=t<=5, 최댓값 5')


def parse(s_):
    return sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1))


got = [parse(s_) for s_ in S2['ans']]
assert got == [A1, A2, A3] == [-24, 34, 5], got

# ---- 원문 D47 직접 풀이: 19
bo = F.I['D47'][0]; assert F.I['D47'][2] == '19' and r'[t-1,\ t+1]' in bo
okO = []
for rv in [R(i, 8) for i in range(-80, -8)]:            # 최고차 1, x=-1 극소 ⇔ r<-1
    fo, fpo = fam(rv, lead=1, xm=-1, ym=2)
    vals_o = {gmax(fpo, R(i, 10) - 3 - 1, R(i, 10) - 3 + 1, min) for i in range(21)}
    if len(vals_o) == 1: okO.append((rv, fo, vals_o.pop()))
assert len(okO) == 1 and okO[0][0] == -3
fo, k = okO[0][1], okO[0][2]
assert fo.subs(x, 1) + k == 19
print('D47 원문 OK: r=-3, k=-3, f(1)+k=19')

# ---- 답이 서로 다르고 본문 수와 다름
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>', '', txt))}
assert BODY == {1, 2, 3, 7}, BODY
assert len(set(got)) == 3 and not ({abs(v) for v in got} & BODY)
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p = {}; exec(open(p7).read(), _p)
    s1 = {sp.Integer(m) for a_ in _p['SITEMS']['S1']['ans'] for m in re.findall(r'\\\((-?\d+)\\\)', a_)}
    assert not (s1 & set(got)), s1
    print('서답형1 답과 겹치지 않음', sorted(s1))

# ---- 오답 경로 값
W = S2['wrong']
w1 = [fp1.subs(x, 2), fp1.subs(x, 9)]; assert w1 == [3, -144]
fc, fpc = fam(3)                                          # 원문 습관: 가운데 t=2 → 꼭짓점 2 → r=3
w2 = fc.subs(x, 3); assert w2 == 6
w3 = [3, max(tv for tv in ts if gmax(fpc, tv - 2, tv + 2) == gmax(fpc, 0, 4))]; assert w3 == [3, 4]
assert A1 not in w1 and A2 != w2 and A3 not in w3
for wv in (r'\(3\)', r'-144', r'\(6\)', r'\(4\)'): assert wv in W, wv
print('실수 경로 값 모두 정답과 다름:', w1, w2, w3)

# ---- 우회로 점검 (답만 3단계: 선지 소거·역대입은 해당 없음)
# ① 정수 짐작: 공통부분의 첫 정수 p=2(가운데) → 6 ≠ 34 / ② 범위 논법: p 범위만으로 극댓값이 정해지지 않음(증가함수의 끝 필요)
assert lmax.subs(r, 3) != A2 and len({lmax.subs(r, rv) for rv in ok}) > 1
# ③ 구간 끝 일치: (3) 답이 주어진 범위 끝 3이 아님, (2) 답이 r=3(가운데)이 아님
assert A3 != 3
# ⑥ 첫 갈래: 원문처럼 꼭짓점을 공통점 하나로 잡으면 (2) 6, (3) 4 — 모두 오답
print('우회로: 가운데 꼭짓점·범위 끝·첫 정수 모두 오답')

# ---- 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
# '[1,3]에서 일정'을 빼면 r에 제한이 없어 극댓값의 최댓값이 없음
assert lmax.subs(r, 100) > A2
abl("'[1,3]에서 g 일정'(2)", '필요(빼면 극댓값이 한없이 커짐)')
# 'x=1에서 극솟값'(극소)을 빼고 f'(1)=0만 두면 r<1도 허용 → 그때 x=r이 극소, x=1이 극대: 극댓값 f(1)=2, 판정 범위 달라짐
ok_any = [rv for rv in [R(i, 8) for i in range(-24, 72)] if rv != 1 and const_on(fam(rv)[1])]
assert min(ok_any) > 1 and max(ok_any) == 5
abl("'극솟값'의 종류(극소)", '원문 표현(종류는 일정 조건에서도 나옴: r<1이면 꼭짓점이 [1,3] 밖, 원문 D47도 같음). x=1에서 극값(f\'(1)=0)과 값 2는 필요')
assert len({gmax(sp.diff(-x**3 + a0 * x**2, x), 0, 2) for a0 in (3, 4, 5)}) == 3
abl("'x=1에서 극값'", "필요(빼면 f'의 영점이 정해지지 않아 (1)·(2)가 정해지지 않음)")
# '극솟값 2'의 값을 빼면 극댓값이 정해지지 않음
abl("'극솟값 2'의 값", '필요(빼면 극댓값이 상수만큼 정해지지 않음)')
# 구간 길이 4 → 원문 길이 2면 공통점이 한 점(p=2), 극댓값 6
ok2 = [rv for rv in grid if len({gmax(fam(rv)[1], R(i, 20) + 1 - 1, R(i, 20) + 1 + 1) for i in range(41)}) == 1]
assert ok2 == [3]
abl('구간 [t-2, t+2](길이 4)', '필요(길이 2이면 꼭짓점 2 하나, 극댓값 6)')
# (1) x=3 극대를 빼면 g(6)이 정해지지 않음
assert len({gmax(fam(rv)[1], 5, 9) for rv in (3, 4, 5)}) == 3
abl('(1) x=3에서 극댓값', '필요(빼면 g(7)이 r에 따라 다름)')

# ---- 형식
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert pts == [2, 4, 4] and sum(pts) == 10 and all('답만' in w for _, w in S2['subs'])
for qq in subs: assert '합' not in qq and '모든' not in qq and '개수' not in qq
for bad_w in ('이러한', '이와 같은', '오직', '넓이', '실근', '만나', '교점', '절댓값', '증가', '감소', '접선', '부정적분', '주기', '속한다', '생각하자', '마다', '중근'):
    assert bad_w not in txt, bad_w
assert not re.search(r"[fgh]'?\\?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt) and not re.search(r"\((?:x-[a-z]|x\+[a-z])\)\^", txt)
assert '<br' not in txt and '<div' not in txt and 'fig' not in txt
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]: assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
head = [l_ for l_ in open(os.path.join(HERE, 'p7b.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r'34|꼭짓점|\b[rp]\s*=|최댓값|공통', l_) for l_ in head), head
for k_ in ('vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops', 'key', 'src', 'level', 'var', 'note', 'sol', 'rubric', 'fast', 'wrong', 'cand'):
    assert k_ in S2, k_
assert S2['db_ref'] == 'D47 후보_순위 3·4' and S2['bunseok'] is False and S2['level'] == '중상' and S2['cand'] == 'AS2'
assert '학교식_예외' in S2['note']
# 이전 회차·N제와 같은 본문 없음
B = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B)):
    pd = os.path.join(B, r_, 'parts')
    if r_ == '27회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if fn.endswith('.py') and not fn.startswith('verify'):
            t_ = open(os.path.join(pd, fn)).read()
            assert not ('계수는 \\(-1\\)이고' in t_ and 't-2,\\ t+2' in t_ and '최댓값을 \\(g(t)\\)' in t_), (r_, fn)
print('ALL OK')
