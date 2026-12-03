# -*- coding: utf-8 -*-
# A18 2판 (18회 18번 후보, 원문 M30, db_ref 'M30 킬러 설계A') 검증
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
for w_ in ('오직', '이러한', '이와 같은', '<img', '<br', '<div', '가능한 모든', '값의 합', '의 합은', '개수', '실근', '넓이', '\\log'):
    assert w_ not in full, w_
assert full.count('\\int') == 1 and r'\int_a^{a+2}f(x)\,dx\)의 값은?' in it['body']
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
from fractions import Fraction as Fr
import numpy as np
AL, BE, FA, FB = float(al), float(be), float(fa), float(fb)             # 극값은 정수가 아니므로 정수 부분은 실수 계산으로 충분
fq = lambda a: -a**3 + 9*a**2 - 26*a + 30
def roots_of(k):
    """f(a)=k의 실근. 유리근은 Fraction으로, 나머지는 float로."""
    out = []
    for r in np.roots([-1, 9, -26, 30 - k]):
        if abs(r.imag) > 1e-9: continue
        r = float(r.real); q = Fr(round(r*6), 6)
        out.append(q if fq(q) == k else r)
    return out
def nmin(a, va, nat=True):
    """x>a에서 f(x)<n이 항상 성립하는 자연수(정수) n의 최솟값. va=f(a)(정확한 값). f는 x→∞에서 -∞."""
    cr = [v for c, v in ((AL, FA), (BE, FB)) if c > a]                    # 범위 안의 극값(실제로 갖는 값)
    top = max(cr) if cr else None
    if top is not None and top >= va: r = math.floor(top) + 1             # 최댓값을 실제로 가짐 → n>top
    else: r = math.ceil(va)                                               # f(a)에 가까워지기만 함 → n≥f(a)
    return max(r, 1) if nat else r
def mmax(a, va, nat=True):
    """x<a에서 f(x)>m이 항상 성립하는 자연수(정수) m의 최댓값(없으면 None). f는 x→-∞에서 +∞."""
    cr = [v for c, v in ((AL, FA), (BE, FB)) if c < a]
    bot = min(cr) if cr else None
    if bot is not None and va >= bot: r = math.ceil(bot) - 1              # 최솟값을 실제로 가짐 → m<bot
    else: r = math.floor(va)                                              # f(a)에 가까워지기만 함 → m≤f(a)
    return None if (nat and r < 1) else r
import math
# 수치 격자로 nmin·mmax 자체를 따로 확인(정수가 아닌 함숫값에서)
fn = sp.lambdify(x, f, 'math')
for a0 in (0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 1.9, 2.45, 3.6, 4.2):
    S = max(fn(a0 + 1e-9 + k*0.0005) for k in range(40000)); I = min(fn(a0 - 1e-9 - k*0.0005) for k in range(40000))
    n_, m_ = nmin(a0, fn(a0)), mmax(a0, fn(a0))
    assert n_ == max(1, math.floor(S) + 1), (a0, n_, S)                   # 상한이 정수가 아니면 도달 여부와 무관하게 floor+1
    assert (m_ is None and I < 1) or m_ == math.ceil(I) - 1, (a0, m_, I)
okA = lambda a, k, nat=True: nmin(float(a), k, nat) == k + 1
okB = lambda a, k, nat=True: mmax(float(a), k, nat) == k
# (가): f(a)+1이 자연수이므로 f(a)=k는 정수. k를 넓게 훑어 f(a)=k의 실근을 모두 검사
solA = sorted({r for k in range(-50, 3000) for r in roots_of(k) if okA(r, k)})
assert solA == [2, 3, 5], solA
print('(가)를 만족시키는 a:', [int(v) for v in solA])
assert [okB(a, fq(a)) for a in solA] == [True, False, False]
sol = [a for a in solA if okB(a, fq(a))]
assert sol == [2]
CH = [Fr(v) for v in it['choices']]
J = lambda a0: sp.integrate(f, (x, a0, a0 + 2))                          # 묻는 값
JV = {a0: J(a0) for a0 in (1, 2, 3, 4, 5)}
assert JV == {1: 14, 2: 12, 3: 10, 4: -4, 5: -42}, JV
assert CH[it['ans'] - 1] == JV[2] and it['ans'] == 2 and it['choices'] == ['10', '12', '14', '16', '18']
assert sp.integrate(-x**3 + x + 6, (x, -1, 1)) == 12                     # sol의 치환 계산
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] > 0
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
print('정답 유일: a =', sol[0], '→ 정적분', JV[2], '→ 선지', it['ans'])
tab = {int(a): (nmin(float(a), fq(a)), fq(a), okA(a, fq(a)), mmax(float(a), fq(a)), okB(a, fq(a))) for a in map(Fr, (1, 2, 3, 4, 5))}
for a, v in tab.items(): print(f'  a={a}: f(a)={v[1]}, n 최솟값 {v[0]} (가){"O" if v[2] else "X"}, m 최댓값 {v[3]} (나){"O" if v[4] else "X"}')
assert [(tab[a][2], tab[a][4]) for a in (1, 2, 3, 4, 5)] == [(False, True), (True, True), (True, False), (False, False), (True, False)]
assert tab[1][0] == 12 and tab[1][3] == 12 and tab[4][0] == 6 and tab[3][3] == 5 and tab[5][0] == 1 and tab[5][3] is None
assert [a for a in tab if tab[a][2]] == [2, 3, 5] and [a for a in tab if tab[a][4]] == [1, 2]
# 오답 경로 값이 선지에 남는지: (가)만 확인 → a=3의 값 ①, (나)만 확인 → a=1의 값 ③. a=4·5의 값은 선지 밖
assert str(JV[3]) == it['choices'][0] and str(JV[1]) == it['choices'][2] and set(it['wrongs']) == {str(JV[3]), str(JV[1])}
assert all(str(JV[k]) not in it['choices'] for k in (4, 5))
# 정답 12는 본문의 수와 다름, 정수 a 가운데 선지 값을 주는 것은 1, 2, 3뿐(0..8)
assert {k: J(k) for k in range(-3, 9) if str(J(k)) in it['choices']} == {1: 14, 2: 12, 3: 10}
print('오답 경로: (가)만 → a=3 →', JV[3], '(①) / (나)만 → a=1 →', JV[1], '(③) / a=4, 5 →', JV[4], JV[5], '(선지 밖)')
# 습관 풀이(늘 한 칸): (가) n=7 → f(a)=6 → 2,3,4 / (나) m=5 → f(a)=5는 유리근 없음
assert sorted(roots_of(6)) == [2, 3, 4] and all(isinstance(r, float) for r in roots_of(5))
print('습관 풀이: (가) a=2,3,4가 모두 남고 (나) f(a)=5는 선지에 없음 → 정답으로 가지 않음')

# ---------- 조건 빼 보기 ----------
cntB = sum(1 for k in range(1, 60) for r in roots_of(k) if okB(r, k))
assert cntB > 10
print(f'ABLATION 18 (가): 필요(빼면 (나)를 만족시키는 a가 f(a)=1..59에서만 {cntB}개 — 정해지지 않음)')
print('ABLATION 18 (나): 필요(빼면 a=2, 3, 5)')
s2 = [r for k in range(1, 60) for r in roots_of(k) if nmin(float(r), k) == k and okB(r, k)]
assert len(s2) > 3
print(f'ABLATION 18 (가)의 f(a)+1 → f(a): 필요(a가 {len(s2)}개 이상 — 정해지지 않음)')
assert [a for a in solA if mmax(float(a), fq(a)) == fq(a) - 1] == [3]
print('ABLATION 18 (나)의 f(a) → f(a)-1: 필요(a=3, 값 10으로 바뀜)')
assert J(2) != J(sp.Rational(5, 2)) and sp.integrate(f, (x, 2, 3)) != 12
print('ABLATION 18 적분 구간의 길이 2: 필요(길이를 바꾸면 값이 달라짐)')
solZ = sorted({r for k in range(-200, 3000) for r in roots_of(k) if okA(r, k, False)})
assert solZ == [2, 3] and [a for a in solZ if okB(a, fq(a), False)] == [2] and okB(5, 0, False) and not okA(5, 0, False)
print('ABLATION 18 자연수 → 정수: 답은 그대로 2. a=5가 (가)에서 빠지고 (나)에는 들어감(원문의 말이라 그대로 둠)')
print('ALL OK')
