# -*- coding: utf-8 -*-
# 26회 서답형2 (J66 후보_순위 2, 답만 3단계) 검증 1판 · author='claude'
# 정답 · 허용되는 a 전수(정확 + 수치 부호 표본) · 원문 J66 직접 풀이 · 오답 경로 · 우회로 · 조건 빼 보기 · 형식
import sympy as sp, os, sys, re
t, a = sp.symbols('t a', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---- 본문 수치가 파일과 같은지
txt = S2['body'] + S2.get('after', '') + ''.join(qq for qq, _ in S2['subs'])
assert r"\[v(t)=-t(t-3)(t-a)(t-a-1)\]" in S2['body']
assert r"실수 \(a\)에 대하여 시각 \(t=0\)일 때 원점을 출발하여" in S2['body'] and r'a\ge0' not in S2['body']
assert S2['subs'][0][0].startswith(r"\(a=0\)일 때") and '횟수' in S2['subs'][0][0]
assert '한 번만 바뀌도록 하는' in S2['subs'][1][0] and r"\(k\)의 최댓값" in S2['subs'][1][0]
assert '한 번만 바뀔 때' in S2['subs'][2][0] and r"시각 \(t=1\)에서의 점 \(\mathrm{P}\)의 위치의 최솟값" in S2['subs'][2][0]

V = -t * (t - 3) * (t - a) * (t - a - 1)


def change_times(av, vexpr=V, count_zero=False):
    """출발한 후(t>0) v의 부호가 바뀌는 시각: 홀수 중복도의 양수 근 (count_zero면 t=0도 셈 — 빼 보기용)"""
    rs = sp.roots(sp.Poly(sp.expand(vexpr.subs(a, av)), t))
    return sorted(r for r, m in rs.items() if (r > 0 or (count_zero and r == 0)) and m % 2 == 1)


def sample_changes(av, vexpr=V, hi=12, n=4800):
    """수치 표본: (0, hi]에서 부호가 실제로 바뀌는 횟수 (근 근처는 피해서 비교)"""
    f = sp.lambdify(t, vexpr.subs(a, av))
    xs = [hi * (i + R(1, 3)) / n for i in range(n)]
    sg = [1 if f(float(x)) > 0 else (-1 if f(float(x)) < 0 else 0) for x in xs]
    sg = [s for s in sg if s != 0]
    return sum(1 for i in range(len(sg) - 1) if sg[i] != sg[i + 1])


# ---- 허용되는 a 전수: 격자 + 특수점에서 정확 판정, 표본과 대조
grid = sorted(set([R(i, 24) for i in range(-24 * 6, 24 * 6 + 1)] + [R(-1), R(0), R(2), R(3), R(-1, 2), R(1, 7), R(-10), R(-37, 3)]))
allowed = []
for av in grid:
    ct = change_times(av)
    if av in (R(-1), R(0), R(2), R(3), R(1), R(-1, 2), R(5, 2)) or av.q in (1, 2, 3):
        assert len(ct) == sample_changes(av), (av, ct)
    if len(ct) == 1: allowed.append(av)
assert allowed == [av for av in grid if av <= -1 or av in (2, 3)], [x for x in allowed if x > -1]
assert all(len(change_times(av)) == 2 for av in grid if -1 < av <= 0)                # (ⅱ) 두 번
assert all(len(change_times(av)) == 3 for av in grid if av > 0 and av not in (2, 3))  # (ⅲ) 세 번
assert all(change_times(av) == [3] for av in grid if av <= -1)
# 일반 a에 대한 정확 판정(반직선 전체): a<=-1이면 a, a+1 <= 0이라 양수 근은 3(단근)뿐
av_s = sp.Symbol('av_s', real=True)
assert sp.factor(V.subs(a, -1)) == sp.factor(-t**2 * (t + 1) * (t - 3))
print('허용되는 a: a<=-1 또는 a=2 또는 a=3 (격자', len(grid), '점 정확 판정 + 부호 표본 대조)')

# (1)
A1 = len(change_times(0)); assert A1 == 2 and change_times(0) == [1, 3]
assert sp.factor(V.subs(a, 0)) == sp.factor(-t**2 * (t - 1) * (t - 3))
print('S2 (1) OK: a=0이면 t=1, t=3에서 두 번')

# (2)
times = {}
for av in allowed: times.setdefault(change_times(av)[0], []).append(av)
assert set(times) == {2, 3, 4} and times[2] == [2] and times[4] == [3]
A2 = max(times); assert A2 == 4
assert sp.factor(V.subs(a, 2)) == sp.factor(-t * (t - 2) * (t - 3)**2) and sp.factor(V.subs(a, 3)) == sp.factor(-t * (t - 3)**2 * (t - 4))
print('S2 (2) OK: 바꾸는 시각 a<=-1 → 3, a=2 → 2, a=3 → 4, k의 최댓값 4')

# (3) 원점 출발 → t=1에서의 위치 = ∫_0^1 v
g = sp.expand(sp.integrate(V, (t, 0, 1)))
assert g == R(7, 6) * a**2 - R(1, 3) * a - R(1, 5)
assert sp.integrate(-t**3 * (t - 3), (t, 0, 1)) == R(11, 20) and sp.integrate(-t**2 * (t - 3), (t, 0, 1)) == R(3, 4) and sp.integrate(-t * (t - 3), (t, 0, 1)) == R(7, 6)
vert = sp.solve(sp.diff(g, a), a)[0]; assert vert == R(1, 7) and g.subs(a, vert) == R(-47, 210)
gv = {x: g.subs(a, x) for x in (-1, 2, 3, 0)}
assert gv == {-1: R(13, 10), 2: R(19, 5), 3: R(93, 10), 0: R(-1, 5)}
# 반직선 a<=-1에서 g는 감소(도함수 음수) → 끝 a=-1에서 최소
assert all(sp.diff(g, a).subs(a, x) < 0 for x in [R(-1), R(-2), R(-50)])
allowed_wide = [R(i, 8) for i in range(-8 * 60, -7)] + [R(2), R(3)]
assert all(len(change_times(x)) == 1 for x in allowed_wide[::40] + [R(2), R(3)])
A3 = min(g.subs(a, x) for x in allowed_wide); assert A3 == R(13, 10)
assert [x for x in allowed_wide if g.subs(a, x) == A3] == [R(-1)]
print('S2 (3) OK: g(a)=7a²/6-a/3-1/5, a<=-1에서 a=-1이 최소, 최솟값 13/10')


def parse(s_):
    m = re.search(r'\\\((-?)\\dfrac\{?(\d+)\}?\{?(\d+)\}?\\\)', s_)
    if m: return R(int(m[2]), int(m[3])) * (-1 if m[1] else 1)
    return sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1))


got = [parse(s_) for s_ in S2['ans']]
assert got == [A1, A2, A3] == [2, 4, R(13, 10)], got
print('S2 답 확인(파일의 ans와 계산값 일치)')

# ---- 원문 J66 직접 풀이: a>=0, -t(t-1)(t-a)(t-2a), ∫_0^2 최댓값 4/15 (③)
Vo = -t * (t - 1) * (t - a) * (t - 2 * a)
og = sorted(set([R(i, 48) for i in range(0, 48 * 4 + 1)] + [R(1, 2), R(1)]))
ok_o = [x for x in og if len(change_times(x, Vo)) == 1]
assert ok_o == [0, R(1, 2), 1], ok_o
go = sp.expand(sp.integrate(Vo, (t, 0, 2)))
assert [go.subs(a, x) for x in ok_o] == [R(-12, 5), R(-11, 15), R(4, 15)]
assert F.I['J66'][2] == '③' and F.I['J66'][1][2] == r'\dfrac4{15}'
print('J66 원문 OK: a=0, 1/2, 1 → 최댓값 4/15 (③)')

# ---- 답이 서로 다르고 본문에 나온 수와 다름. 서답형1 답과도 다름
BODY = {sp.Integer(v) for v in re.findall(r'\d+', txt)}
ANS = {A1, A2, A3}
assert len(ANS) == 3 and not (ANS & BODY), (ANS, BODY)
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p7 = {}; exec(open(p7).read(), _p7)
    S1nums = set()
    for a_ in _p7['SITEMS']['S1']['ans']:
        for mm in re.findall(r'\\\((.*?)\\\)', a_):
            mm2 = re.sub(r'^\(\d\)\s*', '', mm)
            if re.fullmatch(r'-?\d+', mm2): S1nums.add(sp.Integer(mm2))
            m = re.fullmatch(r'(-?)\\dfrac\{(\d+)\}\{(\d+)\}', mm2)
            if m: S1nums.add(R(int(m[2]), int(m[3])) * (-1 if m[1] else 1))
    assert not (ANS & S1nums), ('서답형1 답과 겹침', ANS & S1nums)
    print('서답형1 답과 겹치지 않음', sorted(S1nums))
else:
    print('서답형1(p7.py) 없음: 답 겹침은 나중에 다시 확인')
p1 = os.path.join(HERE, 'p1.py')
if os.path.exists(p1):
    _p = {}; exec(open(p1).read(), _p)
    if 1 in _p.get('ITEMS', {}): print('1번 본문(수직선 운동 장치 대조):', _p['ITEMS'][1]['body'][:200])
else:
    print('p1.py 없음: 1번(M23) 수직선 운동 장치 대조는 나중에')

pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [3, 3, 4] and all('답만' in w for _, w in S2['subs']) and len(S2['subs']) == 3
for qq, _ in S2['subs']: assert '합' not in qq and '모든' not in qq and '곱' not in qq and '개수' not in qq
assert '이러한' not in txt and '이와 같은' not in txt and '오직' not in txt
assert '<br>' not in txt and '<div' not in txt and 'fig' not in txt
for w in ('속한다', '생각하자', '마다', '중근', '접선', '넓이'): assert w not in txt, w
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]:
        assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
# 머리 주석에 풀이 없음
head = [l_ for l_ in open(os.path.join(HERE, 'p7b.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r'13/10|a\s*=|a\s*<=|-1|t\^2|최솟값|볼록|g\(a\)', l_) for l_ in head), head

# ---- wrong에 적은 값(실수 경로)이 모두 정답과 다름
Wt = S2['wrong']
w1 = [len(change_times(0, Vo)),                                                     # 원문 a=0(t^3)이면 한 번 → 그 습관으로 1
      len([r for r in sp.roots(sp.Poly(sp.expand(V.subs(a, 0)), t)) if r >= 0])]  # 출발 시각 t=0까지 v=0인 시각을 셈 → 3
assert w1 == [1, 3]
w2 = [3, 2]                                                                         # a=3의 겹친 영점 t=3을 시각으로 / a=2만 찾음
assert 3 in sp.roots(sp.Poly(sp.expand(V.subs(a, 3)), t)) and 3 not in change_times(3)
w3 = [min(g.subs(a, x) for x in (2, 3)),                                            # a>=0만(원문 습관) → 19/5
      min(g.subs(a, x) for x in (-1, 0, 2, 3)),                                     # a=0을 넣음 → -1/5
      g.subs(a, vert)]                                                              # 꼭짓점 → -47/210
assert w3 == [R(19, 5), R(-1, 5), R(-47, 210)]
assert len(change_times(vert)) == 3                                                 # 꼭짓점 a=1/7은 세 번 바꿈
assert A1 not in w1 and A2 not in w2 and A3 not in w3
for wv in (r'\(1\)', r'\(3\)', r'\(2\)', r'\dfrac{19}{5}', r'-\dfrac15', r'-\dfrac{47}{210}'): assert wv in Wt, wv
print('실수 경로 값이 모두 정답과 다름:', w1, w2, w3)

# ---- 우회로 점검(답만 3단계라 선지 소거·역대입은 해당 없음)
# ① 정수 짐작: (3) 답이 정수가 아님 / ② 범위 논법: (3)은 반직선의 끝 + 두 점 비교 — 볼록성만으로 '꼭짓점'이 답이 되지 않음
assert not A3.is_integer and A3 != g.subs(a, vert)
# ③ 구간 끝 일치: 적분 끝 t=1을 넣은 값·고정 영점 3이 답이 아님
assert A2 != 3 and A3 not in (V.subs({a: -1, t: 1}), V.subs({a: 2, t: 1}))
# ⑥ 첫 갈래: 원문처럼 양수 영점 겹침(a+1=3)부터 보면 a=2 → (3) 19/5, (2) 2 — 모두 오답
assert g.subs(a, 2) != A3 and change_times(2)[0] != A2
print('우회로: 정수 짐작·꼭짓점·적분 끝 값·첫 갈래(a=2) 모두 오답')

# ---- 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
# '한 번만'을 빼면 (3)은 모든 실수 a에서의 최솟값 = 꼭짓점 값
abl("'한 번만 바뀔 때'(3)", f"필요(빼면 최솟값 {g.subs(a, vert)}, a=1/7)")
assert g.subs(a, vert) != A3
# 판정 점검: 반직선의 닫힌 끝 a=-1(v=-t^2(t+1)(t-3), t=0에서만 겹침)을 빼면 최솟값이 없음
inf_open = min(g.subs(a, x) for x in [R(-1) - R(1, 10**k) for k in range(1, 6)])
assert inf_open > A3 and all(g.subs(a, R(-1) - R(1, 10**k)) > A3 for k in range(1, 6))
print('판정 점검 S2 닫힌 끝 a=-1: 빼면 a<-1에서 최솟값이 없고 두 점만 보면 19/5로 감')
# 범위 제한 a>=0을 다시 넣으면 (3)이 19/5 — 원문 조건 삭제가 일함
abl("실수 a(원문 a≥0 삭제)", f"필요(a≥0이면 (3) {min(g.subs(a, x) for x in (2, 3))})")
# '원점을 출발'을 빼면 t=1에서의 위치가 정해지지 않음
x0 = sp.Symbol('x0')
assert sp.simplify((x0 + g).subs(a, -1) - A3) == x0
abl("원점을 출발", "필요(빼면 t=1에서의 위치가 출발 위치만큼 정해지지 않음)")
# (1)의 a=0, (2)의 '한 번만' — 빼면 묻는 값이 정해지지 않음
assert len(change_times(1)) == 3 and len(change_times(R(-1, 2))) == 2
abl("(1) a=0", "필요(a마다 횟수 1·2·3으로 다름)")
mx_all = max(max(change_times(x)) for x in grid if change_times(x))
assert mx_all > A2 or mx_all != A2
abl("(2) '한 번만 바뀌도록'", f"필요(빼면 a에 따라 시각이 계속 커져 최댓값 없음, 격자 위 최대 {mx_all})")
# 부호 -를 +로 바꾸면 (3)은 최댓값 문제가 됨(최솟값 없음) — 극단 교체와 짝
gp = -g
assert all(gp.subs(a, x) > gp.subs(a, x - 1) for x in [R(-1), R(-5)])
abl("속도식 앞의 -", "필요(+이면 a→-∞에서 위치가 한없이 작아져 최솟값 없음)")

# ---- 형식: 필드
for k_ in ('vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops', 'key', 'src', 'level', 'var', 'note', 'sol', 'rubric', 'fast', 'wrong'):
    assert k_ in S2, k_
assert S2['db_ref'] == 'J66 후보_순위 2' and S2['bunseok'] is False and S2['level'] == '중상'
assert '학교식_예외' in S2['note']
print('ALL OK')
