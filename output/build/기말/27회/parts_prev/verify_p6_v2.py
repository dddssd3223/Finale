# -*- coding: utf-8 -*-
# A18 2판 (27회 18번, 원문 M26, db_ref 'M26 후보_순위 5') 검증
# 원문 풀이 · 정답 유일(실수 m 전수) · 선지 등차 · 오답 경로 · 조건마다 따로 적용한 후보표 · 우회로 여섯 · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
t, m, s = sp.symbols('t m s', real=True)
SRC = open(os.path.join(HERE, 'p6.py'), encoding='utf-8').read()
ns = {}; exec(SRC, ns)
it = ns['ITEMS'][18]

# ---------- 형식 · 메타 ----------
assert list(ns['ITEMS']) == [18] and it['cand'] == 'A18' and it['key'] == 'M26'
assert it['db_ref'] == 'M26 후보_순위 5' and it['level'] == '최상' and it['bunseok'] is False
assert set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
assert 'core' not in it and len(it['wrongs']) >= 2
full = it['body'] + ' '.join(v for _, v in it['cond'])
for w_ in ('오직', '<img', '<br', '<div', 'style', '값의 합', '모든', '이러한', '중근', r'\sum', '넓이', '최댓값', '최솟값',
           '개수', '보기', 'cases', '|', r'\int', '주기', '만나', '접', '실근', '교점', '증가', '감소', '(t-', '(x-', '(t+', '(x+'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert it['body'].rstrip().endswith('가속도는?') and '상수 \\(m\\)' in it['body']
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
assert not re.search(r'm\s*=|(?<![A\w])18(?!번)|(?<!utf)-8|g\(|중근|갈래|s=', head) and '풀이' in head
print('형식 · 메타 OK')

X = t**4/4 - 3*t**3 + 9*t**2 + m*t
V = sp.diff(X, t); A = sp.diff(V, t)
assert sp.expand(V - (t**3 - 9*t**2 + 18*t + m)) == 0

def changes(mv):
    """t>0에서 v의 부호가 바뀌는 횟수 (홀수 중복도 양근 수, 무리수 m은 sqrt(3) 확대체에서 sqf 분해)"""
    P = sp.Poly(sp.expand(V.subs(m, mv)), t, extension=sp.sqrt(3))
    cnt = 0
    for fac, k in P.sqf_list()[1]:
        if k % 2 == 0: continue
        for r in sp.Poly(fac.as_expr(), t).nroots(n=40):
            if abs(sp.im(r)) < 1e-25 and sp.re(r) > 1e-25: cnt += 1
    return cnt
def origin_turns(mv):
    """t>0에서 x=0이고 v의 부호가 바뀌는 시각"""
    xv = sp.expand(X.subs(m, mv)); vv = sp.expand(V.subs(m, mv))
    out = []
    for r in set(sp.real_roots(sp.Poly(xv, t))):
        if r > 0 and sp.simplify(vv.subs(t, r)) == 0:
            from collections import Counter
            k = Counter(sp.real_roots(sp.Poly(vv, t)))[r]
            if k % 2 == 1: out.append(r)
    return out

# ---------- 원문 M26 ----------
vO = 2*t**3 - 6*t + 7 - m
def chO(mv):
    from collections import Counter
    C = Counter(sp.real_roots(sp.Poly(vO.subs(m, mv), t)))
    return sum(1 for r, k in C.items() if r > 0 and k % 2 == 1)
good = [mv for mv in range(-5, 15) if chO(mv) == 2]
assert good == [4, 5, 6] and sum(good) == 15 and F.I['M26'][2] == '⑤' and F.I['M26'][1][4] == '15'
print('원문 M26: m=4,5,6, 합 15 OK')

# ---------- (나)의 후보: x(s)=0, v(s)=0, s>0 ----------
sol = sp.solve([X.subs(t, s), V.subs(t, s)], [s, m], dict=True)
cand = sorted({(d[s], d[m]) for d in sol if d[s].is_real and d[s] > 0}, key=lambda p: p[0])
assert cand == [(2, -8), (6, 0)], cand
for sv, mv in cand:   # 두 후보 모두 부호가 바뀌는 근 (나 만족)
    assert origin_turns(mv) == [sv]
print('(나) 후보: s=2(m=-8), s=6(m=0) — 둘 다 원점에서 방향 전환 OK')

# ---------- (가): 횟수 함수 전수 ----------
M6 = 6*sp.sqrt(3)
loc = sorted(sp.solve(sp.diff(V, t), t))
assert [sp.simplify(V.subs(m, 0).subs(t, c)) for c in loc] == [M6, -M6]
table = {}
for mv in [-20, -11, -M6, -10*sp.Rational(1, 2), -8, -3, -1, 0, sp.Rational(1, 2), 5, 10, M6, 11, 20]:
    table[mv] = changes(mv)
assert table[-8] == 3 and table[0] == 2 and table[M6] == 0 and table[-M6] == 1
assert table[-20] == 1 and table[-3] == 3 and table[5] == 2 and table[20] == 0 and table[sp.Rational(1, 2)] == 2
# (가) 만족 집합 = [0, 6√3): 경계 판정 · 구간 대표값
assert all(changes(mv) == 2 for mv in (0, sp.Rational(1, 100), 3, 10, M6 - sp.Rational(1, 100)))
assert all(changes(mv) != 2 for mv in (-sp.Rational(1, 100), M6, M6 + 1, -M6, -6))
print('(가) 횟수표: m<-6√3:1, m=-6√3:1(중근), (-6√3,0):3, m=0:2(출발 시각 근), (0,6√3):2, m=6√3:0(중근), 그 위:0 OK')

# (가) '세 번' 만족 집합 = (-6√3, 0): 경계 판정
assert all(changes(mv) == 3 for mv in (-sp.Rational(1, 100), -1, -8, -10, -M6 + sp.Rational(1, 100)))
assert all(changes(mv) != 3 for mv in (0, -M6, -M6 - 1, sp.Rational(1, 2), M6))
print("(가) '세 번' ⇔ -6√3<m<0 (m=0은 출발 시각 근이라 두 번, m=-6√3은 중근이라 한 번) OK")

# ---------- 정답 ----------
fin = [(sv, mv) for sv, mv in cand if changes(mv) == 3]
assert fin == [(2, -8)]
ANS = A.subs(t, 2)
assert ANS == -6 and sp.factor(X.subs(m, -8)) == t*(t - 8)*(t - 2)**2/4
ch = [sp.Integer(int(c)) for c in it['choices']]
assert ch[it['ans'] - 1] == ANS and it['ans'] == 5
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and abs(ch[1] - ch[0]) == 6
print('정답 a(2) = -6 (⑤) 유일 OK')

# ---------- 오답 경로 ----------
naive = lambda mv: len([r for r in set(sp.real_roots(sp.Poly(V.subs(m, mv), t))) if r >= 0])   # t=0 근도 셈
W = {'18': A.subs(t, 6), '0': 0}
assert W['18'] == 18 and A.subs(t, 0) == 18          # m=0 갈래 · t=0 정지 오독 모두 18
assert naive(0) == 3 and naive(-8) == 3              # t=0 근을 세면 두 갈래 모두 (가) 통과 → 18 고를 여지
assert sp.factor(X.subs(m, 0) - t**2*(t - 6)**2/4) == 0   # 완전제곱 → m=0 짐작
assert all(sp.simplify(A.subs(t, c)) == 0 for c in sp.solve(sp.diff(V, t), t))   # v의 극값 시각에서 a=0 (오답 0)
for w_ in it['wrongs']:
    assert w_ in it['choices'] and sp.Integer(int(w_)) == W[w_]
print('오답 경로 OK: 18(m=0 갈래: 완전제곱 짐작 · t=0 근 셈 · t=0 정지 오독) · 0(방향 전환 순간 a=0 착각)')

# ---------- 후보표 (조건마다 따로) ----------
print('후보표: (가)만 → -6√3<m<0 (원점 방향 전환이 있는 m은 -8뿐; 나머지는 묻는 시각 없음)')
for mv in (-1, -3, -5, -10):
    assert origin_turns(mv) == []
print('        (나)만 → m=0 (가속도 18), m=-8 (가속도 -6) · 둘 다 → m=-8')
assert {A.subs(t, sv) for sv, _ in cand} == {-6, 18}

# ---------- 우회로 여섯 ----------
# ① 정수 짐작: (가) 범위 첫 정수 m=-1, 끝 정수 -10 → 원점 방향 전환 없음; 먼저 넣는 m=0은 오답
assert origin_turns(-1) == [] and origin_turns(-10) == [] and A.subs(t, 6) != ANS
# ② 범위 논법: 가속도는 m과 무관, 후보 시각 값 둘이 모두 선지에
assert sp.diff(A, m) == 0 and all(v in ch for v in (-6, 18))
# ③ 구간 끝 일치: 답의 시각 2는 본문 수가 아님
nums = set(re.findall(r'\d+', re.sub(r'\^\d+|<[^>]+>', '', full)))
assert '2' not in nums and '6' not in nums
# ④ 선지 소거: 탈락 갈래 값이 선지에
assert sp.Integer(18) in ch
# ⑤ 선지 역대입: 선지 → 시각 후보
rev = {int(v): [r for r in sp.solve(A - v, t) if r.is_real and r >= 0] for v in ch}
assert sorted(rev[18]) == [0, 6] and sorted(rev[-6]) == [2, 4]
assert all(not r.is_rational for v in (12, 6, 0) for r in rev[v])
m4 = sp.solve(V.subs(t, 4), m)[0]; assert m4 == 8 and origin_turns(m4) == []   # s=4: 원점 아님
assert changes(-8) == 3 and changes(0) == 2   # 역대입 후에도 (가) 판정(숨은 경우) 필요
# ⑥ 첫 갈래: 먼저 잡는 m=0(완전제곱 · t=0)은 오답
assert A.subs(t, 6) == 18 != ANS
print('우회로 여섯 OK')

# ---------- 조건 빼 보기 ----------
vals = {A.subs(t, sv) for sv, mv in cand}
assert len(vals) == 2
print('ABLATION 18 (가): 필요(가속도', sorted(vals), ')')
assert len([mv for mv in (-1, -3, -5, -10) if changes(mv) == 3]) == 4
print('ABLATION 18 (나): 필요(-6√3<m<0 무수히 많음, 원점 방향 전환 시각 없음 → 값 안 정해짐)')
assert sorted(A.subs(t, sv) for sv, mv in cand if naive(mv) == 3) == [-6, 18]
print("ABLATION 18 '출발한 후'(t=0 근 제외): 필요(t=0도 세면 m=0, -8 둘 다 → 가속도 18, -6)")

# ---------- sol 대조 ----------
for s_ in (r'\dfrac34(t-2)(t-6)', '(t-2)(t^2-7t+4)', 't(t-3)(t-6)', 'a(2)=12-36+18=-6', 'm=-8'):
    assert s_ in it['sol'], s_
assert ANS != 15
print('sol 대조 OK')
print('ALL OK')
