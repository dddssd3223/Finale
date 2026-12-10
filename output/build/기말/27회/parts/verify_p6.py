# -*- coding: utf-8 -*-
# A18 3판 (27회 18번, 원문 M26, db_ref 'M26 후보_순위 5') 검증
# 원문 풀이 · 정답 유일(실수 m 전수) · 선지 등차 · 오답 경로 · 조건마다 따로 적용한 후보표 · 우회로 여섯 · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
t, m, s = sp.symbols('t m s', real=True)
R = sp.Rational
SRC = open(os.path.join(HERE, 'p6.py'), encoding='utf-8').read()
ns = {}; exec(SRC, ns)
it = ns['ITEMS'][18]

# ---------- 형식 · 메타 ----------
assert list(ns['ITEMS']) == [18] and it['cand'] == 'A18' and it['key'] == 'M26'
assert it['db_ref'] == 'M26 후보_순위 5' and it['level'] == '최상' and it['bunseok'] is False
assert set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
assert 'core' not in it and len(it['wrongs']) >= 2
full = it['body'] + ' '.join(v for _, v in (it.get('cond') or []))
for w_ in ('오직', '<img', '<br', '<div', 'style', '값의 합', '모든', '이러한', '중근', r'\sum', '넓이', '최댓값', '최솟값',
           '개수', '보기', 'cases', '|', r'\int', '주기', '만나', '접', '실근', '교점', '증가', '감소', '(t-', '(x-', '(t+', '(x+'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('속도는?') and '상수 \\(m\\)' in it['body'] and '세 번째로' in it['body'] and '처음으로' in it['body']
assert len(re.findall(r'(?<![a-zA-Z\\])m(?![a-su-zA-Z])', re.sub(r'\\mathrm\{[^}]*\}', '', full))) == 2   # m은 소개와 위치식에만
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
assert not re.search(r'm\s*=|50|g\(|중근|갈래|s=|t=2|t=5', head) and '풀이' in head
print('형식 · 메타 OK')

X = t**4/3 - 4*t**3 + 15*t**2 + m*t
V = sp.diff(X, t); A = sp.diff(V, t)

def odd_roots(expr):
    """t>0에서 부호가 바뀌는 근(홀수 중복도), 오름차순"""
    P = sp.Poly(sp.expand(expr), t)
    out = []
    for fac, k in P.sqf_list()[1]:
        if k % 2 == 0: continue
        out += [r for r in sp.Poly(fac.as_expr(), t).real_roots() if r > 0]
    return sorted(out, key=lambda r: float(r))
def turns(mv): return odd_roots(V.subs(m, mv))
def first_cross(mv):
    """출발한 후 처음으로 원점을 지나는(x=0, t>0) 시각"""
    zs = sorted({r for r in sp.Poly(sp.expand(X.subs(m, mv)), t).real_roots() if r > 0}, key=float)
    return zs[0] if zs else None

# ---------- 원문 M26 ----------
vO = 2*t**3 - 6*t + 7 - m
good = [mv for mv in range(-5, 15) if len(odd_roots(vO.subs(m, mv))) == 2]
assert good == [4, 5, 6] and sum(good) == 15 and F.I['M26'][2] == '⑤' and F.I['M26'][1][4] == '15'
print('원문 M26: m=4,5,6, 합 15 OK')

# ---------- 원점에서 방향 전환: x(s)=0, v(s)=0, s>0 (실수 m 전수) ----------
sol = sp.solve([X.subs(t, s), V.subs(t, s)], [s, m], dict=True)
cand = sorted({(d[s], d[m]) for d in sol if d[s].is_real and d[s] > 0}, key=lambda p: p[0])
assert cand == [(3, -18), (5, R(-50, 3))], cand
for sv, mv in cand:
    assert sv in turns(mv) and X.subs({m: mv, t: sv}) == 0
print('원점에서 방향 전환 후보: s=3(m=-18), s=5(m=-50/3) OK')

# ---------- 순서 판정 ----------
T1, T2 = turns(-18), turns(R(-50, 3))
assert len(T1) == 3 and len(T2) == 3                       # 두 갈래 모두 세 번 → 횟수로는 못 가름
assert T1.index(3) == 1 and T2.index(5) == 2                # s=3은 두 번째, s=5는 세 번째
assert sp.expand(V.subs(m, -18) - (2*(t - 3)*(2*t**2 - 12*t + 9)/3)) == 0
assert sp.expand(V.subs(m, R(-50, 3)) - (2*(t - 5)*(2*t**2 - 8*t + 5)/3)) == 0
assert all(not r.is_rational for r in T1 if r != 3) and all(not r.is_rational for r in T2 if r != 5)
fin = [(sv, mv) for sv, mv in cand if len(turns(mv)) >= 3 and turns(mv)[2] == sv]
assert fin == [(5, R(-50, 3))]
print('순서: m=-18 → t=3은 두 번째(탈락), m=-50/3 → t=5는 세 번째 OK')

# ---------- 정답 ----------
MV = R(-50, 3)
assert sp.expand(X.subs(m, MV) - (t*(t - 2)*(t - 5)**2/3)) == 0
assert first_cross(MV) == 2
ANS = V.subs({m: MV, t: 2})
assert ANS == 6
ch = [sp.Integer(int(c)) for c in it['choices']]
assert ch[it['ans'] - 1] == ANS and it['ans'] == 2
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch[1] - ch[0] == 6
print('정답 v(2) = 6 (②) 유일 OK')

# ---------- 오답 경로 ----------
W = {}
assert first_cross(-18) == 3 and V.subs({m: -18, t: 3}) == 0
W['0'] = V.subs({m: -18, t: 3})                         # 작은 근 갈래: 처음 원점 t=3(방향 전환)
assert V.subs({m: MV, t: 5}) == 0                        # 정답 갈래에서 조건의 순간 t=5를 씀 → 0
assert sp.expand(X.subs(m, -18) - (t*(t - 6)*(t - 3)**2/3)) == 0
W['18'] = V.subs({m: -18, t: 6})                         # 작은 근 갈래 + 원점을 가로지르는 t=6
assert W['18'] == 18
assert sp.diff(t*(t - 2)*(t - 5)**2, t).subs(t, 2) == 18  # 1/3 빠뜨림
for w_ in it['wrongs']:
    assert w_ in it['choices'] and sp.Integer(int(w_)) == W[w_]
print('오답 경로 OK: 0(s=3 갈래 · 조건의 순간 t=5) · 18(s=3 갈래 가로지름 t=6 · 1/3 누락)')

# ---------- 후보표 (조건마다 따로) ----------
lo, hi = -18 - 2*sp.sqrt(6), -18 + 2*sp.sqrt(6)
loc = sorted(sp.solve(sp.diff(V, t), t), key=float)
assert [sp.simplify(V.subs(m, 0).subs(t, c)) for c in loc] == [18 + 2*sp.sqrt(6), 18 - 2*sp.sqrt(6)]
for mv in (-21, -20, -19, -15, -14):
    assert len(turns(mv)) == 3 and lo < mv < hi
for mv in (-23, -13, -10, 0):
    assert len(turns(mv)) != 3
assert all(lo < mv < hi for _, mv in cand)
print('후보표: 세 번 바뀜만 → -18-2√6<m<-18+2√6 (무수히 많음, 두 후보 모두 안)')
print('        원점에서 방향 전환만 → m=-18, m=-50/3 · 세 번째로까지 → m=-50/3')
# 횟수로는 두 후보를 못 가르고 순서만 가른다
assert len(turns(-18)) == len(turns(MV)) == 3

# ---------- 우회로 여섯 ----------
# ① 정수 짐작: 정답 m은 정수 아님, 정수 후보 -18은 오답
assert not MV.is_integer and V.subs({m: -18, t: first_cross(-18)}) != ANS
# ② 범위 논법: 세 번 범위 안 m마다 처음 원점 시각 · 속도가 다름(범위만으로 값 안 정해짐)
vals = {V.subs({m: mv, t: first_cross(mv)}) for mv in (-21, -19, -15, -14) if first_cross(mv)}
assert len(vals) >= 3
# ③ 구간 끝 일치: 답의 시각 2는 조건의 순간 5와 다름, 조건의 순간을 쓰면 오답 0
assert first_cross(MV) != 5 and V.subs({m: MV, t: 5}) in ch and V.subs({m: MV, t: 5}) != ANS
nums = set(re.findall(r'\d+', re.sub(r'\^\d+|<[^>]+>', '', full)))
assert '2' not in nums and '6' not in nums
# ④ 선지 소거: 탈락 갈래 값이 모두 선지에
assert all(sp.Integer(int(w_)) in ch for w_ in ('0', '18'))
# ⑤ 선지 역대입: 선지 v → m=v-v0(T)인데 T(처음 원점 시각)가 m에 따라 달라 역대입 경로 없음
Ts = {first_cross(mv) for mv in (-21, -18, MV, -15)}
assert len(Ts) >= 3
# ⑥ 첫 갈래: 작은 근 s=3 → 오답(0 또는 18)
assert W['0'] != ANS and W['18'] != ANS
print('우회로 여섯 OK')

# ---------- 조건 빼 보기 ----------
a1 = {V.subs({m: mv, t: first_cross(mv)}) for _, mv in cand}
assert a1 == {0, 6}
print("ABLATION 18 '세 번째로'(→ 원점에서 방향 전환): 필요(답", sorted(a1), ')')
c2 = [(sv, mv) for sv, mv in cand if turns(mv).index(sv) == 1]
assert c2 == [(3, -18)] and V.subs({m: -18, t: first_cross(-18)}) != ANS
print("ABLATION 18 '세 번째'→'두 번째': 답 달라짐(m=-18)")
zs = sorted({r for r in sp.Poly(sp.expand(X.subs(m, MV)), t).real_roots() if r > 0}, key=float)
assert zs == [2, 5] and {V.subs({m: MV, t: z}) for z in zs} == {6, 0}
print("ABLATION 18 '처음으로': 필요(원점 시각 2, 5 → 속도 6, 0)")
assert X.subs(t, 0) == 0 and V.subs({m: MV, t: 0}) != ANS
print("ABLATION 18 '출발한 후': 필요(t=0도 원점 → 속도", V.subs({m: MV, t: 0}), ')')

# ---------- sol 대조 ----------
for s_ in ('(t-3)(t-5)', '(t-3)(2t^2-12t+9)', '(t-5)(2t^2-8t+5)', r'm=-\dfrac{50}{3}', r'\dfrac13t(t-2)(t-5)^2', '=6'):
    assert s_ in it['sol'], s_
assert ANS != 15
print('sol 대조 OK')
print('ALL OK')
