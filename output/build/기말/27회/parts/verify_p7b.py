# -*- coding: utf-8 -*-
# 27회 서답형2 (D47 후보_순위 3, 답만 3단계) 검증 2판 · author='claude'
# 정답 · 꼭짓점 전수(격자) · 원문 D47 직접 풀이 · 오답 경로 · 우회로 · 조건 빼 보기 · 형식
import sympy as sp, os, sys, re
x, r = sp.symbols('x r', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S2['body']; subs = [q for q, _ in S2['subs']]
txt = bd + ''.join(subs)
assert r"최고차항의 계수는 \(1\)이고, 함수 \(f(x)\)는 \(x=-1\)에서 극댓값 \(10\)을 갖는다" in bd
assert r"함수 \(f'(x)\)의 닫힌구간 \([t-1,\ t+1]\)에서의 최솟값을 \(g(t)\)" in bd
assert r"\(1\le t\le3\)인 모든 실수 \(t\)에 대하여 \(g(t)\)의 값은 일정하다" in bd
assert '극솟값' in subs[0] and r"\(g(t)=0\)" in subs[1] and '최솟값' in subs[1] and r"\(g(t)=-15\)" in subs[2] and '최댓값' in subs[2]


def fam(rv, lead=1, xm=-1, ym=10):
    fp = 3 * lead * (x - xm) * (x - rv)
    return sp.integrate(fp, (x, xm, x)) + ym, fp


def gfun(fp, a, b, mode=min):
    v = sp.solve(sp.diff(fp, x), x)
    c = [fp.subs(x, a), fp.subs(x, b)] + [fp.subs(x, q) for q in v if a <= q <= b]
    return mode(c)


def kind(f, at):
    fp = sp.diff(f, x); e = R(1, 100)
    if fp.subs(x, at) != 0: return None
    lo, hi = fp.subs(x, at - e), fp.subs(x, at + e)
    return 'max' if lo > 0 > hi else ('min' if lo < 0 < hi else None)


def const_on(fp, lo=1, hi=3, w=1, n=40, mode=min):
    return len({gfun(fp, lo + R(i * (hi - lo), n) - w, lo + R(i * (hi - lo), n) + w, mode) for i in range(n + 1)}) == 1


# ---- 함수 꼴: x=-1 극대 ⇔ r>-1
for rv in [R(i, 4) for i in range(-24, 40)]:
    assert (kind(fam(rv)[0], -1) == 'max') == (rv > -1), rv
grid = [R(i, 8) for i in range(-7, 8 * 12)]                 # r in (-1, 12)
ok = [rv for rv in grid if const_on(fam(rv)[1])]
assert ok == [5], ok
f, fp = fam(5)
assert sp.expand(f) == x**3 - 6 * x**2 - 15 * x + 2 and kind(f, 5) == 'min' and kind(f, -1) == 'max' and f.subs(x, -1) == 10
A1 = f.subs(x, 5); assert A1 == -98
print('S2 (1) OK: 허용 r=5 하나(격자 전수), f=x^3-6x^2-15x+2, 극솟값 -98')

ts = [R(i, 8) for i in range(-8 * 12, 8 * 16)]
G = {tv: gfun(fp, tv - 1, tv + 1) for tv in ts}
z0 = [tv for tv in ts if G[tv] == 0]; assert z0 == [-2, 6]
A2 = min(z0)
z15 = [tv for tv in ts if G[tv] == -15]; assert z15 == [-1, 5]
A3 = max(z15)
# 정확 판정(조각): t<1 → f'(t+1), 1<=t<=3 → -27, t>3 → f'(t-1)
t = sp.Symbol('t', real=True)
assert all(G[tv] == (fp.subs(x, tv + 1) if tv < 1 else (-27 if tv <= 3 else fp.subs(x, tv - 1))) for tv in ts)
assert sorted(sp.solve(fp.subs(x, t + 1), t)) == [-2, 4] and sorted(sp.solve(fp.subs(x, t - 1), t)) == [0, 6]
assert sorted(sp.solve(fp.subs(x, t - 1) + 15, t)) == [1, 5] and sorted(sp.solve(fp.subs(x, t + 1) + 15, t)) == [-1, 3]
print('S2 (2) OK: g(t)=0 ⇔ t=-2, 6 → 최솟값 -2 / (3) g(t)=-15 ⇔ t=-1, 5 → 최댓값 5')

got = [sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1)) for s_ in S2['ans']]
assert got == [A1, A2, A3] == [-98, -2, 5], got

# ---- 원문 D47 직접 풀이: 19
bo = F.I['D47'][0]; assert F.I['D47'][2] == '19' and r'[t-1,\ t+1]' in bo
okO = []
for rv in [R(i, 8) for i in range(-80, -8)]:
    fo, fpo = fam(rv, lead=1, xm=-1, ym=2)
    if kind(fo, -1) != 'min': continue
    if const_on(fpo, -3, -1): okO.append((rv, fo, gfun(fpo, -4, -2)))
assert len(okO) == 1 and okO[0][0] == -3 and okO[0][1].subs(x, 1) + okO[0][2] == 19
print('D47 원문 OK: r=-3, k=-3, f(1)+k=19')

# ---- 답이 서로 다르고 본문 수·서답형1 답과 다름
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>', '', txt))}
assert BODY == {1, 3, 10, 0, 15}, BODY
assert len(set(got)) == 3 and not ({abs(v) for v in got} & BODY)
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p = {}; exec(open(p7).read(), _p)
    s1 = {sp.Integer(m) for a_ in _p['SITEMS']['S1']['ans'] for m in re.findall(r'\\\((-?\d+)\\\)', a_)}
    assert not (s1 & set(got)), s1
    print('서답형1 답과 겹치지 않음', sorted(s1))

# ---- 오답 경로 값
W = S2['wrong']
w1 = [fp.subs(x, 2), (x**3 - 6 * x**2 + 15 * x + 2).subs(x, 5)]; assert w1 == [-27, 52]
w2 = [min(sp.solve(fp.subs(x, t), t)), min(tv for tv in ts if tv < 1 and fp.subs(x, tv - 1) == 0)]; assert w2 == [-1, 0]
w3 = [max(sp.solve(fp.subs(x, t) + 15, t)), max(tv for tv in ts if tv > 1 and fp.subs(x, tv + 1) == -15)]; assert w3 == [4, 3]
assert G[R(3)] == -27 and G[R(1)] == -27                    # t=3, t=1은 실제로 -27
assert A1 not in w1 and A2 not in w2 and A3 not in w3
for wv in ("(2)=-27", r'=52\)', r'작은 근 \(-1\)', r'\(t=0\)', r'큰 근 \(4\)', r'\(t=3\)'): assert wv in W, wv
print('실수 경로 값 모두 정답과 다름:', w1, w2, w3)

# ---- 우회로 (답만 3단계: 선지 소거·역대입 해당 없음)
# ① 정수 짐작/③ 구간 끝 일치: (2)(3) 답이 범위 끝 1, 3이나 꼭짓점 2가 아님
assert A2 not in (1, 2, 3) and A3 not in (1, 2, 3)
# ⑥ 첫 갈래: g=f'(t)로 보는 습관 → -1, 4 (오답)
print('우회로: 범위 끝·꼭짓점·g=f\'(t) 습관 모두 오답')

# ---- 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
assert len({fam(rv)[0].subs(x, rv) for rv in (3, 5, 7)}) == 3 and all(kind(fam(rv)[0], -1) == 'max' for rv in (3, 5, 7))
abl("'[1,3]에서 g 일정'", '필요(빼면 r이 정해지지 않음: r=3, 5, 7 모두 x=-1 극대)')
okmin = [rv for rv in [R(i, 8) for i in range(-80, 80)] if kind(fam(rv)[0], -1) == 'min' and const_on(fam(rv)[1])]
assert okmin == []
abl("'극댓값'(종류)", '필요(극솟값이면 r<-1이라 꼭짓점 2가 불가능, 만족시키는 f 없음)')
assert len({fam(5, ym=v)[0].subs(x, 5) for v in (0, 10, 20)}) == 3
abl("'극댓값 10'(값)", '필요(빼면 (1)의 극솟값이 정해지지 않음)')
ok4 = [rv for rv in grid if const_on(fam(rv)[1], w=2)]
assert len(ok4) > 1
abl('구간 길이 2(=t 범위 길이)', f'필요(길이 4이면 꼭짓점이 범위로 남아 r 여럿: {ok4[0]}~{ok4[-1]})')

# ---- 형식
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert pts == [3, 3, 4] and sum(pts) == 10 and all('답만' in w for _, w in S2['subs'])
for qq in subs: assert '합' not in qq and '모든' not in qq and '개수' not in qq
for bad_w in ('이러한', '이와 같은', '오직', '넓이', '실근', '만나', '교점', '절댓값', '증가', '감소', '접선', '부정적분', '주기', '속한다', '생각하자', '마다', '중근'):
    assert bad_w not in txt, bad_w
assert "f'(x)\\)의 최댓값" not in txt                        # 12번 M40 낱말과 겹치지 않음
assert not re.search(r"[fgh]'?\\?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt) and not re.search(r"\((?:x-[a-z]|x\+[a-z])\)\^", txt)
assert '<br' not in txt and '<div' not in txt and 'fig' not in txt
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]: assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
head = [l_ for l_ in open(os.path.join(HERE, 'p7b.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r'98|꼭짓점|\b[rp]\s*=|극솟값|공통', l_) for l_ in head), head
for k_ in ('vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops', 'key', 'src', 'level', 'var', 'note', 'sol', 'rubric', 'fast', 'wrong', 'cand'):
    assert k_ in S2, k_
assert S2['db_ref'] == 'D47 후보_순위 3' and S2['bunseok'] is False and S2['level'] == '중상' and S2['cand'] == 'AS2'
assert '학교식_예외' in S2['note'] and '17회 11번' in S2['note']
B = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B)):
    pd = os.path.join(B, r_, 'parts')
    if r_ == '27회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if fn.endswith('.py') and not fn.startswith('verify'):
            o_ = {}
            try: exec(open(os.path.join(pd, fn)).read(), o_)
            except Exception: continue
            for k_, it in list(o_.get('ITEMS', {}).items()) + list(o_.get('SITEMS', {}).items()):
                b_ = str(it.get('body', ''))
                assert not ('극댓값 \\(10\\)' in b_ and 't-1,\\ t+1' in b_ and 'g(t)' in b_), (r_, fn, k_)
print('ALL OK')
