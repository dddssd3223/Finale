# -*- coding: utf-8 -*-
# A18 재출제 1판 (22회 18번 후보, 원문 M31, db_ref 'M31 킬러 설계A') 검증
# 원문 풀이 · g(t)=n(t+a)+n(t-a) 확인 · (a, b) 정확 후보 전수 + 격자 전수 · 정답 유일 · 선지 등차 · 갈래별 값
# · 우회로 여섯(정수 짐작 · 범위 논법 · 구간 끝 일치 · 선지 소거 · 선지 역대입 · 첫 갈래) · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x = sp.Symbol('x', real=True); A, B = sp.symbols('a b', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'M31' and it['ans'] == 1 and it['db_ref'] == 'M31 킬러 설계A' and it['level'] == '최상'
assert it['core']['axis'] == '①' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['bunseok'] is False and set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}   # 분담표: 계수 ●
assert [c[0] for c in it['cond']] == ['가', '나'] and len(it['wrongs']) >= 2
assert '예상 체감' in it['note'] and '겹침 점검' in it['note']
for w_ in ('정수 짐작', '범위 논법', '구간 끝 일치', '선지 소거', '선지 역대입', '첫 갈래'):
    assert w_ in it['note'], w_
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '<img', '<br', '<div', 'style=', '값의 합', '모든', r'\sum', 'Σ', '최솟값', '최댓값', '미분가능', '수직선', '속도', '접선', '접하', '이러한', '이와 같은', r'\lim'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('값은?') and r'f(x)=x^3-6x^2+9x+b' in it['body'] and r'|f(x)-t|=a' in it['body'] and r'\(f(a)\)의 값은?' in it['body']
assert it['cond'][0][1] == r"\(g(8)=g(14)=3\)" and it['cond'][1][1] == r"\(g(12)=4\)"
P_, Q_, R_ = 8, 14, 12      # 조건에 쓰인 t의 값

# ---------- 원문 M31 ----------
fo = x**3 - 3*x**2 - 9*x + 10
def go(t):
    if t < 0: return 0
    return len(set(sp.Poly(fo - t, x).real_roots()) | set(sp.Poly(fo + t, x).real_roots()))
assert sp.solve(sp.diff(fo, x), x) == [-1, 3] and fo.subs(x, -1) == 15 and fo.subs(x, 3) == -17
ho = lambda t: go(t) - go(t - 2)
disc = [c for c in sorted({0, 15, 17, 2, 19}) if not (ho(c - R(1, 7)) == ho(c) == ho(c + R(1, 7)))]
assert disc == [0, 2, 15, 19] and sum(disc) == 36
assert F.I['M31'][2] == '⑤' and F.I['M31'][1][4] == '36'
print('원문 M31: h(t)=g(t)-g(t-2)의 불연속점 0, 2, 15, 19 (t=17에서 지워짐), 합 36 (⑤) OK')

# ---------- 변형: 개수 함수 ----------
fb = x**3 - 6*x**2 + 9*x + B
assert sp.expand(sp.diff(fb, x) - 3*(x - 1)*(x - 3)) == 0 and fb.subs(x, 1) == B + 4 and fb.subs(x, 3) == B
def g_exact(t, av, bv):      # 방정식 |f(x)-t|=a의 서로 다른 실근의 개수를 실근을 직접 세어 구함
    if av < 0: return 0
    ff = fb.subs(B, bv)
    return len(set(sp.Poly(ff - t - av, x).real_roots()) | set(sp.Poly(ff - t + av, x).real_roots()))
def n(s, bv): return 1 if (s < bv or s > bv + 4) else (2 if (s == bv or s == bv + 4) else 3)
def g(t, av, bv):            # a>0: 두 직선 y=t+a, y=t-a의 교점 개수의 합
    return n(t + av, bv) + n(t - av, bv)
for av in [R(i, 2) for i in range(1, 13)]:
    for bv in [R(j, 2) for j in range(8, 26, 3)]:
        for t in [R(k, 2) for k in range(0, 44, 3)] + [bv - av, bv + av, bv + 4 - av, bv + 4 + av]:
            assert g(t, av, bv) == g_exact(t, av, bv), (t, av, bv)
assert all(g_exact(R_, 0, bv) <= 3 for bv in range(0, 20))      # a=0이면 g<=3, a<0이면 0 → (나)에서 a>0
print('g(t)=n(t+a)+n(t-a) (a>0) 실근 직접 세기와 일치 OK')

# g(t)=3인 t의 자리: a<=2이면 b-a, b+4+a 둘, a>2이면 b-a<b+4-a<b+a<b+4+a 넷
for av in [R(i, 4) for i in range(1, 30)]:
    bv = sp.Integer(0)
    pts = sorted({bv - av, bv + 4 - av, bv + av, bv + 4 + av} | {R(k, 8) for k in range(-100, 100)})
    three = [t for t in pts if g(t, av, bv) == 3]
    assert three == ([bv - av, bv + 4 + av] if av <= 2 else [bv - av, bv + 4 - av, bv + av, bv + 4 + av]), av
    if av == 2: assert g(bv + 2, av, bv) == 4
    if av < 2: assert g(bv + av, av, bv) == 5 and g(bv + 4 - av, av, bv) == 5

# ---------- (a, b) 정확 후보 전수 ----------
def cands(pts, val3=True):
    """g(p)=3 ⇔ t±a 중 하나가 극값(b 또는 b+4), 다른 하나는 [b, b+4] 밖. 일차 연립 16가지 전수."""
    S = set()
    opts = lambda p: [sp.Eq(p + A, B + 4), sp.Eq(p + A, B), sp.Eq(p - A, B + 4), sp.Eq(p - A, B)]
    for e1 in opts(pts[0]):
        for e2 in opts(pts[1]):
            for d in sp.solve([e1, e2], [A, B], dict=True):
                assert A in d and B in d      # 연립마다 해가 하나이거나 없음(매개변수 해 없음)
                if d[A] > 0 and all(g(p, d[A], d[B]) == 3 for p in pts): S.add((d[A], d[B]))
    return sorted(S)
C = cands([P_, Q_])
assert C == [(1, 9), (3, 7), (3, 11), (5, 9)], C
g12 = {ab: g(R_, *ab) for ab in C}
assert g12 == {(1, 9): 5, (3, 7): 4, (3, 11): 3, (5, 9): 2}
sols = [ab for ab in C if g12[ab] == 4]
assert sols == [(3, 7)]
# 격자 전수(실근 직접 세기): a, b를 1/4 간격으로
hit = []
for i in range(1, 49):
    for j in range(-8, 100):
        av, bv = R(i, 4), R(j, 4)
        if g(P_, av, bv) == 3 and g(Q_, av, bv) == 3:
            assert (av, bv) in C, (av, bv)
            if g(R_, av, bv) == 4: hit.append((av, bv))
assert hit == [(3, 7)]
aA, bA = sols[0]
assert g_exact(P_, aA, bA) == 3 and g_exact(Q_, aA, bA) == 3 and g_exact(R_, aA, bA) == 4
Qf = lambda av, bv: av**3 - 6*av**2 + 9*av + bv        # 묻는 값 f(a)
ansv = Qf(aA, bA); assert ansv == 7 == fb.subs({B: bA, x: aA})
CH = [sp.Integer(int(c)) for c in it['choices']]
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] == 2
assert CH[it['ans'] - 1] == ansv
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
TEXTNUM = {6, 9, P_, Q_, 3, R_, 4}
assert ansv not in TEXTNUM
for f_ in ('p4.py', 'p5.py'):
    if os.path.exists(os.path.join(HERE, f_)):
        n_ = {}; exec(open(os.path.join(HERE, f_)).read(), n_)
        for k_, v_ in n_['ITEMS'].items():
            if k_ in (16, 17) and set(it['choices']) == set(v_['choices']): print('[주의] 선지가', k_, '번과 같음')
print('정답 유일: (a, b) =', (aA, bA), '→ f(a) =', ansv, '→ 선지', it['ans'])

# ---------- 갈래별 값 ----------
val = {ab: Qf(*ab) for ab in C}
assert val == {(1, 9): 13, (3, 7): 7, (3, 11): 11, (5, 9): 29}
assert CH.index(val[(1, 9)]) == 3 and CH.index(val[(3, 11)]) == 2 and val[(5, 9)] not in CH
assert set(it['wrongs']) == {str(val[(1, 9)]), str(val[(3, 11)])}
assert len(set(g12.values())) == 4      # 네 갈래의 g(12)가 모두 달라 (나)가 세 갈래를 서로 다른 값으로 버림
print('갈래: (1, 9) 표준 그림(g(12)=5) → ④ 13 / (3, 11) 극솟값 쪽(g(12)=3) → ③ 11 / (5, 9) 엇갈림(g(12)=2) → 29(선지 없음) / (3, 7) 정답 ① 7')

# ---------- 우회로 여섯 ----------
# ① 정수 짐작: 작은 정수 쌍 전수에서 두 조건을 만족하는 것은 (3, 7)뿐
assert [(av, bv) for av in range(1, 7) for bv in range(0, 21) if g(P_, av, bv) == 3 and g(Q_, av, bv) == 3 and g(R_, av, bv) == 4] == [(3, 7)]
# ② 범위 논법: (나)만으로는 f(a)가 선지 다섯 값을 모두 낼 수 있음
onlyN = {}
for i in range(1, 41):
    for j in range(-40, 120):
        av, bv = R(i, 4), R(j, 4)
        if g(R_, av, bv) == 4:
            v = Qf(av, bv)
            if v in CH: onlyN.setdefault(v, (av, bv))
assert set(onlyN) == set(CH)
# ③ 구간 끝 일치: 묻는 점 a=3이 극소점(기록), 조건에 쓰인 t의 값 8, 14, 12와는 다름
assert aA == 3 and aA not in (P_, Q_, R_)
# ④ 선지 소거: (가)만으로 남는 후보의 값 13, 11, 7은 선지에, 29는 없음(기록)
assert sorted(v for v in val.values() if v in CH) == [7, 11, 13]
# ⑤ 선지 역대입: 묻는 값은 미지수 둘의 식 → 선지 값 하나에 (a, b)가 무수히 많음
for c_ in CH:
    assert len({(av, c_ - (av**3 - 6*av**2 + 9*av)) for av in (1, 2, 3, 4)}) == 4
# ⑥ 첫 갈래: 표준 그림(a<2, 두 직선이 함께 극값 사이에 들 수 있음)의 후보는 (1, 9)이고 오답
assert [ab for ab in C if ab[0] < 2] == [(1, 9)] and (1, 9) != (aA, bA)
print('우회로: 정수 쌍 전수 (3, 7)뿐 / (나)만으로는 지우는 선지 없음 / 묻는 점 a=3=극소점(기록) / 후보 값 13·11·7 선지에, 29 없음(기록) / 역대입 불가(미지수 둘) / 첫 갈래 (1, 9) 오답')

# ---------- 조건 빼 보기 ----------
assert len({val[ab] for ab in C}) == 4
print('ABLATION 18 (나): 필요(빼면 후보 넷 → f(a) = 13, 7, 11, 29)')
def free(p):     # g(p)=3과 g(12)=4만으로 남는 (a, b) (격자)
    out = set()
    for i in range(1, 41):
        for j in range(-40, 120):
            av, bv = R(i, 4), R(j, 4)
            if g(p, av, bv) == 3 and g(R_, av, bv) == 4: out.add(Qf(av, bv))
    return out
f14, f8 = free(Q_), free(P_)
assert len(f14) > 5 and len(f8) > 5
print('ABLATION 18 (가) g(8)=3: 필요(빼면 격자에서만 f(a)가', len(f14), '가지)')
print('ABLATION 18 (가) g(14)=3: 필요(빼면 격자에서만 f(a)가', len(f8), '가지)')
for v_, ab_ in ((5, (1, 9)), (3, (3, 11)), (2, (5, 9))):
    assert [ab for ab in C if g12[ab] == v_] == [ab_]
print('ABLATION 18 (나)의 값: 필요(5, 3, 2로 바꾸면 답이 13, 11, 29로 바뀜)')
print('ALL OK')
