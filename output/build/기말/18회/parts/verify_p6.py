# -*- coding: utf-8 -*-
# A18 1판 (18회 18번 후보, 원문 M30, db_ref 'M30 킬러 설계A') 검증
# 원문 풀이 · (가)(나)의 자연수 끝값을 임계점으로 전수 계산 · 정답 유일 · 선지 등차 · 갈래별 값 · 오답 경로 재현 · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x = sp.symbols('x', real=True)
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'M30' and it['ans'] == 2 and it['db_ref'] == 'M30 킬러 설계A'
assert it['core']['axis'] == '②' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['level'] == '최상' and it['effect'] == '어려워짐' and it['bunseok'] is False and '함정 추가' not in it['vtype']
assert set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}          # 분담표: 계수 ●
assert [c[0] for c in it['cond']] == ['가', '나'] and 'bogi' not in it and 'after' not in it
assert it['body'].rstrip().endswith('값은?')
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '이러한', '이와 같은', '<img', '<br', '<div', '가능한 모든', '값의 합', '의 합은', '개수', '실근', '넓이', '\\int', '\\log'):
    assert w_ not in full, w_
assert '\\[' not in full and not any(ln.startswith((' ', '\t')) for ln in full.split('\n'))
for kk in ('sol', 'fast', 'wrong', 'note', 'var', 'body'):
    assert '<' not in it[kk].replace('<br>', ''), kk
assert '<br>' not in it['body']
for _, c in it['cond']:
    assert '<' not in c and '>' not in c
for kk in ('setting', 'principle', 'new'):
    assert '<' not in it['core'][kk] and '>' not in it['core'][kk]
head = open(os.path.join(HERE, 'p6.py')).read().split('ITEMS = {')[0]
assert 'a=2' not in head and 'a=2' not in it['core']['new']
# 문장 길이: 원문 이상
plain = lambda s: re.sub(r'<[^>]+>', '', s)
assert len(plain(full)) >= len(plain(F.I['M30'][0])), (len(plain(full)), len(plain(F.I['M30'][0])))

# ---------- 원문 M30 ----------
h = x**2*(3 - x)
assert sp.solve(sp.diff(h, x), x) == [0, 2] and h.subs(x, 2) == 4 and F.I['M30'][2] == '5'
print('원문 M30: x^2(3-x)의 최댓값 4(x=2) → n>4 → 5 OK')

# ---------- 변형 ----------
f = -x**3 + 9*x**2 - 26*x + 30
assert r"f(x)=-x^3+9x^2-26x+30" in it['body']
assert sp.expand(f - (-(x - 3)**3 + (x - 3) + 6)) == 0
assert sp.expand(f - 6 + (x - 2)*(x - 3)*(x - 4)) == 0 and sp.expand(f + (x - 5)*(x**2 - 4*x + 6)) == 0
al, be = sorted(sp.solve(sp.diff(f, x), x), key=lambda v: v.evalf())
assert sp.simplify(al - (3 - sp.sqrt(3)/3)) == 0 and sp.simplify(be - (3 + sp.sqrt(3)/3)) == 0
fa, fb = sp.simplify(f.subs(x, al)), sp.simplify(f.subs(x, be))
assert sp.simplify(fa - (6 - 2*sp.sqrt(3)/9)) == 0 and sp.simplify(fb - (6 + 2*sp.sqrt(3)/9)) == 0
assert 5 < fa < 6 < fb < 7
gt = lambda u, v: sp.N(u - v, 60) > 0
eq = lambda u, v: sp.simplify(u - v) == 0
def nmin(a, nat=True):
    """x>a에서 f(x)<n이 항상 성립하는 자연수(정수) n의 최솟값. f는 x→∞에서 -∞."""
    va = f.subs(x, a)
    cr = [f.subs(x, c) for c in (al, be) if gt(c, a)]                      # 구간 안의 극값(실제로 갖는 값)
    top = max(cr, key=lambda v: sp.N(v, 60)) if cr else None
    if top is not None and (gt(top, va) or eq(top, va)):                  # 최댓값을 실제로 가짐 → n>top
        r = sp.floor(top) + 1
    else:                                                                 # f(a)에 가까워지기만 함 → n≥f(a)
        r = sp.ceiling(va)
    return max(r, 1) if nat else r
def mmax(a, nat=True):
    """x<a에서 f(x)>m이 항상 성립하는 자연수(정수) m의 최댓값(없으면 None). f는 x→-∞에서 +∞."""
    va = f.subs(x, a)
    cr = [f.subs(x, c) for c in (al, be) if gt(a, c)]
    bot = min(cr, key=lambda v: sp.N(v, 60)) if cr else None
    if bot is not None and (gt(va, bot) or eq(va, bot)):                  # 최솟값을 실제로 가짐 → m<bot
        r = sp.ceiling(bot) - 1
    else:                                                                 # f(a)에 가까워지기만 함 → m≤f(a)
        r = sp.floor(va)
    return None if (nat and r < 1) else r
# 수치 격자로 nmin·mmax 자체를 따로 확인
import math
fn = sp.lambdify(x, f, 'math')
def brute(a):
    xs = [a + 10**-9 + k*0.0005 for k in range(40000)]; S = max(fn(v) for v in xs)
    ys = [a - 10**-9 - k*0.0005 for k in range(40000)]; I = min(fn(v) for v in ys)
    return S, I
for a0 in (sp.Rational(1, 2), sp.Rational(3, 2), sp.Rational(5, 2), sp.Rational(7, 2), sp.Rational(9, 2), sp.Rational(11, 2)):
    S, I = brute(float(a0))
    n_, m_ = nmin(a0), mmax(a0)
    assert n_ > S - 1e-6 and (n_ == 1 or n_ - 1 <= S + 1e-3), (a0, n_, S)
    assert m_ is None and I < 1 + 1e-3 or (m_ is not None and m_ < I + 1e-6 and m_ + 1 >= I - 1e-3), (a0, m_, I)
okA = lambda a, nat=True: eq(nmin(a, nat), f.subs(x, a) + 1)
okB = lambda a, nat=True: (mmax(a, nat) is not None) and eq(mmax(a, nat), f.subs(x, a))
# (가): f(a)+1이 자연수이므로 f(a)=k는 0 이상의 정수. k를 넓게 훑어 f(a)=k의 실근을 모두 검사
solA = []
for k in range(-20, 400):
    for r in sp.real_roots(sp.Poly(f - k, x)):
        if okA(r) and r not in solA: solA.append(r)
assert sorted(solA) == [2, 3, 5], solA
print('(가)를 만족시키는 a:', sorted(solA))
assert [okB(a) for a in (2, 3, 5)] == [True, False, False]
sol = [a for a in solA if okB(a)]
assert sol == [2]
CH = [sp.Integer(v) for v in it['choices']]
assert CH[it['ans'] - 1] == sol[0] and it['ans'] == 2
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] > 0
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
print('정답 유일: a =', sol[0], '→ 선지', it['ans'])
# 갈래 표: 선지 다섯 값
tab = {int(a): (nmin(a), f.subs(x, a), okA(a), mmax(a), okB(a)) for a in CH}
for a, v in tab.items(): print(f'  a={a}: f(a)={v[1]}, n 최솟값 {v[0]} (가){"O" if v[2] else "X"}, m 최댓값 {v[3]} (나){"O" if v[4] else "X"}')
assert [(tab[a][2], tab[a][4]) for a in (1, 2, 3, 4, 5)] == [(False, True), (True, True), (True, False), (False, False), (True, False)]
assert tab[1][0] == 12 and tab[1][3] == 12 and tab[4][0] == 6 and tab[3][3] == 5 and tab[5][0] == 1 and tab[5][3] is None
# 조건 하나로 남는 선지 수
assert [int(a) for a in CH if okA(a)] == [2, 3, 5] and [int(a) for a in CH if okB(a)] == [1, 2]
# 습관 풀이(늘 한 칸): (가) n=floor(극댓값)+1=7 → f(a)=6 → 2,3,4 / (나) m=5 → f(a)=5는 유리근 없음
assert sp.real_roots(sp.Poly(f - 6, x)) == [2, 3, 4]
assert all(not r.is_rational for r in sp.real_roots(sp.Poly(f - 5, x)))
print('습관 풀이: (가) a=2,3,4가 모두 남고 (나) f(a)=5는 선지에 없음 → 정답으로 가지 않음')

# ---------- 조건 빼 보기 ----------
cntB = sum(1 for k in range(6, 60) for r in sp.real_roots(sp.Poly(f - k, x)) if okB(r))
assert cntB > 10
print(f'ABLATION 18 (가): 필요(빼면 (나)를 만족시키는 a가 f(a)=6..59에서만 {cntB}개 — 정해지지 않음)')
print('ABLATION 18 (나): 필요(빼면 a=2, 3, 5)')
okA2 = lambda a: eq(nmin(a), f.subs(x, a))
s2 = [r for k in range(1, 60) for r in sp.real_roots(sp.Poly(f - k, x)) if okA2(r) and okB(r)]
assert len(s2) > 3
print(f'ABLATION 18 (가)의 f(a)+1 → f(a): 필요(a가 {len(s2)}개 이상 — 정해지지 않음)')
okB2 = lambda a: (mmax(a) is not None) and eq(mmax(a), f.subs(x, a) - 1)
assert [a for a in solA if okB2(a)] == [3]
print('ABLATION 18 (나)의 f(a) → f(a)-1: 필요(a=3으로 바뀜)')
solZ = [r for k in range(-20, 200) for r in sp.real_roots(sp.Poly(f - k, x)) if okA(r, False)]
assert sorted(set(solZ)) == [2, 3] and [a for a in sorted(set(solZ)) if okB(a, False)] == [2] and okB(5, False) and not okA(5, False)
print('ABLATION 18 자연수 → 정수: 답은 그대로 2. a=5가 (가)에서 빠지고 (나)에는 들어감(원문의 말이라 그대로 둠)')
print('ALL OK')
