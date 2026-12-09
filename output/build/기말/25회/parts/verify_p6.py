# -*- coding: utf-8 -*-
# A18 1판 (25회 18번, 원문 M31, db_ref 'M31 후보_순위 3') 검증
# 원문 값 · 개수함수 정확 판정 · 양수 c 전수(겹침 방정식의 해 + 그 사이 구간마다 한 점) · 조건마다 후보표
# · 정답 유일 · 선지 등차 · 오답 경로 · 우회로 여섯 · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x = sp.Symbol('x', real=True); C = sp.Symbol('c', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'M31' and it['ans'] == 3 and it['db_ref'] == 'M31 후보_순위 3' and it['level'] == '최상'
assert it['bunseok'] is False and 'OP28' in it['ops'] and 'core' not in it and 'cond' not in it and len(it['wrongs']) >= 2
for w_ in ('예상 체감', '후보표', '빼 보기', '정수 짐작', '범위 논법', '구간 끝 일치', '선지 소거', '선지 역대입', '첫 갈래', '7번', '17번', '6회'):
    assert w_ in it['note'], w_
full = it['body']
for w_ in ('오직', '<img', '<br', '<div', 'style=', '값의 합', r'\sum', 'Σ', '보기', '경우', '모든', '중근', '실수 \\(t\\)에 대하여'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert full.rstrip().endswith('개수는?')
head = open(os.path.join(HERE, 'p6.py')).read().split('ITEMS')[0]
for w_ in ('14', '16', '18', '32', '36', '상쇄', '골짜기', '봉우리'):
    assert w_ not in head.replace('2024', '').replace('2022', '').replace('22009-0122', ''), w_   # 머리 주석에 풀이 없음

# ---------- 개수함수 (정확) ----------
def gcount(fx, t):
    """|f(x)|=t의 서로 다른 실근 개수(유리수 t, 정확)."""
    if t < 0: return 0
    if t == 0: return len(set(sp.Poly(fx, x).real_roots()))
    return len(set(sp.Poly(sp.expand((fx - t)*(fx + t)), x).real_roots()))

def disc_pts(fx, k=4, sign=-1):
    """h(t)=g(t)+sign*g(t-k)의 불연속점(정확). 후보점은 0, |f|의 극값, 그 +k."""
    cv = [abs(fx.subs(x, r)) for r in sp.solve(sp.diff(fx, x), x)]
    S = sorted(set([R(0)] + cv)); P = sorted(set(S + [s + k for s in S]))
    e = min([b - a for a, b in zip(P, P[1:])] + [R(1)])/4
    out = []
    for a in P:
        v = [gcount(fx, a + d) + sign*gcount(fx, a + d - k) for d in (-e, 0, e)]
        if len(set(v)) > 1: out.append(a)
    return out

fc = lambda c: x**3 - 6*x**2 + c
# ---------- 원문 M31 ----------
fo = x**3 - 3*x**2 - 9*x + 10
do = disc_pts(fo, 2)
assert do == [0, 2, 15, 19] and sum(do) == 36
assert F.I['M31'][2] == '⑤' and F.I['M31'][1][4] == '36'
print('원문 M31: 불연속 0, 2, 15, 19 (17 상쇄) → 36 OK')

# ---------- 변형: 양수 c 전수 ----------
assert r'f(x)=x^3-6x^2+c' in full and r'h(t)=g(t)-g(t-4)' in full and '양수 \\(c\\)' in full
assert sp.factor(sp.diff(fc(C), x)) == 3*x*(x - 4) and fc(C).subs(x, 0) == C and fc(C).subs(x, 4) == C - 32

def special_c(k=4, lo=None):
    """불연속 후보점이 겹치거나 |f| 모양이 바뀌는 c 전부(선형 방정식의 해). 구간 (-inf,0),(0,32),(32,inf)마다 |f|의 극값이 c의 일차식."""
    out = {R(0), R(32), R(16)}
    for reg, (L1, L2) in {'in': (C, 32 - C), 'out+': (C, C - 32), 'out-': (-C, 32 - C)}.items():
        pts = [sp.Integer(0), L1, L2]; pts = pts + [p + k for p in pts]
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                eq = sp.expand(pts[i] - pts[j])
                if eq.has(C):
                    out |= set(sp.solve(eq, C))
    return sorted(v for v in out if v.is_real)

def table(k=4, sign=-1, rng=(-60, 80)):
    sp_ = [v for v in special_c(k) if rng[0] < v < rng[1]]
    probes = list(sp_) + [(a + b)/2 for a, b in zip(sp_, sp_[1:])] + [sp_[0] - 1, sp_[-1] + 1]
    T = {}
    for c in probes:
        T.setdefault(len(disc_pts(fc(c), k, sign)), []).append(c)
    return {n: sorted(v) for n, v in T.items()}, sp_

T, SP = table()
pos4 = [c for c in T[4] if c > 0]; pos5 = [c for c in T.get(5, []) if c > 0]
assert pos4 == [14, 16, 18, 32, 36], pos4
assert pos5 == [4, 28], pos5
assert set(T) <= {4, 5, 6}
ansv = len(pos4)
CH = [int(v) for v in it['choices']]
assert CH == [3, 4, 5, 6, 7] and len({CH[i + 1] - CH[i] for i in range(4)}) == 1
assert CH[it['ans'] - 1] == ansv == 5
print('양수 c 전수: 4개인 c', pos4, '/ 5개인 c', pos5, '/ 나머지 6개 → 답', ansv, '③ OK')
# 갈래별 점프 확인
for c, t0, expect in ((14, 18, (-2, -2, -2)), (36, 4, (2, 2, 2)), (4, 4, (6, 2, -2)), (28, 4, (6, 2, -2))):
    e = R(1, 10); v = tuple(gcount(fc(c), t0 + d) - gcount(fc(c), t0 + d - 4) for d in (-e, 0, e))
    assert v == expect, (c, v)
assert sp.factor(fc(32)) == (x + 2)*(x - 4)**2
assert disc_pts(fc(16)) == [0, 4, 16, 20] and disc_pts(fc(32)) == [0, 4, 32, 36] and disc_pts(fc(36)) == [0, 8, 36, 40]
print('갈래: 14·18 봉우리 상쇄, 16 높이 같음, 32 골짜기 0, 36 골짜기–t=0 상쇄, 4·28 겹쳐도 불연속 OK')

# ---------- 후보표(조건마다 따로) · 오답 경로 ----------
inner = [c for c in pos4 if c < 32]
assert len(inner) == 3 and 3 in CH                                   # ① 봉우리 둘 그림만
assert len(inner) + 1 == 4 and 4 in CH                               # ② 32 또는 36 하나 놓침
assert len(pos4 + pos5) == 7 and 7 in CH                             # ⑤ 겹치면 상쇄
assert len(inner + pos5 + [32]) == 6 and 6 in CH                     # ④
for w_ in it['wrongs']: assert w_ in it['choices']
print('후보표: 4개 {14,16,18,32,36} / 5개 {4,28} / 오답 경로 3·4·6·7 OK')

# ---------- 우회로 ----------
assert ansv not in (6, 4, 36, 2)                                     # ① 정답이 본문 수 · 원문 답과 다름
assert len([c for c in pos4 if c < 32]) != ansv and len([c for c in pos4 if c >= 32]) != ansv   # ② 범위 하나로 끝나지 않음
assert 32 in pos4                                                    # ③ 경계가 해 [기록]
assert {3, 4, 7} <= set(CH)                                          # ④ 선지 소거 없음
# ⑤ 역대입: 묻는 값이 개수 / ⑥ 첫 갈래(봉우리 둘) 값 3은 오답
assert len(inner) != ansv
print('우회로 6종 점검 OK')

# ---------- 조건 빼 보기 ----------
all4 = T[4]
assert all4 == [-4, 0, 14, 16, 18, 32, 36] and len(all4) == 7
print('ABLATION 18 양수 c: 필요(빼면 c=-4, 0이 더해져 7, 오답 ⑤와 같음)')
assert len(pos5) == 2
print('ABLATION 18 개수 4: 필요(5로 바꾸면 c=4, 28의 2개, 조건이 없으면 c가 무수히 많음)')
Tp, _ = table(4, +1)
assert [c for c in Tp[4] if c > 0] == [16, 32]
print('ABLATION 18 차(상쇄): 필요(g(t)+g(t-4)로 바꾸면 4개인 양수 c는 16, 32뿐)')
for k in (2, 6):
    Tk, _ = table(k)
    assert len([c for c in Tk[4] if c > 0]) == 5
print('[기록] 이동량 2, 6에서도 답 5(구조가 답을 정함)')
print('ALL OK')
