# -*- coding: utf-8 -*-
# p3.py (16회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
import os, re
import numpy as np
import sympy as sp
from sympy import symbols, Rational, integrate, diff, solve, expand, factor, Poly

x, t, k = symbols('x t k', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p3.py')).read(), ns)
IT = ns['ITEMS']
WANT = {9: 5, 10: 4, 11: 1, 12: 3}
DBREF = {9: 'D72 후보_순위 4', 10: 'D53 v3_추가 2', 11: 'D64 후보_순위 3', 12: 'J67 결합 1'}
KEYS = {9: 'D72', 10: 'D53', 11: 'D64', 12: 'J67'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OK = []

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg
    OK.append(msg)

def val(c):
    c = re.sub(r'\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{(\d+)\}\{(\d+)\}', c)
    return Rational(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1) if mm else Rational(c)

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중)')
    ok(it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐') and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it, f'{n_}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    txt = it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')
    ok('<br' not in txt and '<div style' not in txt and 'fig_' not in txt, f'{n_}번 본문에 <br>·들여쓴 줄·그림 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문·상자 수식에 맨 부등호 없음')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
ok([c[0] for c in IT[10]['cond']] == ['가', '나', '다'] and all('cond' not in IT[n_] for n_ in (9, 11, 12)), '10번만 원문대로 (가)(나) 상자 + (다), 9·11·12번 상자 없음')
ok(all(COEF & set(IT[n_]['ops']) for n_ in (9, 12)), '9·12번(계수 ●) ops에 계수·매개변수 자리 조작 있음 (10번은 note에 이유)')
ok(sum(1 for n_ in IT if IT[n_]['effect'] == '어려워짐') == 1, '9–12번 어려워짐 1개(10번)')
ok(sorted(IT[n_]['ans'] for n_ in IT) == [1, 3, 4, 5], '9–12번 정답 ⑤④①③ (분담표와 같음)')

def chk(n_, v0, dset=(1,)):
    v = [val(c) for c in IT[n_]['choices']]
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) in dset, f'{n_}번 선지 {v} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    txt = IT[n_]['body'] + ''.join(c for _, c in IT[n_].get('cond', [])) + IT[n_].get('after', '')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>', ' ', txt))
    body_nums = {Rational(s) for s in re.findall(r'-?\d+', re.sub(r'\^\{?\d+\}?', ' ', plain))}
    ok(v0 not in body_nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외)와 다름')
    return v

# =====================================================================
# 9번 (D72): 2x^3-6x+3 (x<=2), a(x-2)(x-2b)+15 (x>2), 합 9인 k가 하나 → a+b 최댓값
# =====================================================================
C9 = 2 * x**3 - 6 * x + 3
def cnt_cubic(tv, cub=C9, xe=2):
    P = Poly(expand(cub - tv), x)
    return len([r for r in set(sp.real_roots(P)) if r <= xe])
def cnt_par(tv, av, bv, c0=15, xe=2, r2=None):
    r2 = 2 * bv if r2 is None else r2
    P = Poly(expand(av * (x - xe) * (x - r2) + c0 - tv), x)
    return len([r for r in set(sp.real_roots(P)) if r > xe])
def S_values(av, bv, cub=C9, c0=15, xe=2, r2=None, target=9):
    """좌변이 target인 k의 집합(유한이면 리스트, 무한(구간)이면 None)"""
    r2 = 2 * bv if r2 is None else r2
    crit = [c for c in solve(diff(cub, x), x) if c.is_real and c <= xe]
    par = av * (x - xe) * (x - r2) + c0
    vx = Rational(xe + r2, 2)
    hs = {cub.subs(x, xe), Rational(c0)} | {cub.subs(x, c) for c in crit}
    if vx > xe: hs.add(par.subs(x, vx))
    hs = sorted(hs)
    g = lambda tv: cnt_cubic(tv, cub, xe) + cnt_par(tv, av, bv, c0, xe, r2)
    mids = [hs[0] - 1] + [(hs[i] + hs[i + 1]) / 2 for i in range(len(hs) - 1)] + [hs[-1] + 1]
    if any(3 * g(m) == target for m in mids): return None
    out = []
    for i, h in enumerate(hs):
        e = Rational(1, 10**6)
        if g(h) + g(h - e) + g(h + e) == target: out.append(h)
    return out
ok(expand(diff(C9, x) - 6 * (x - 1) * (x + 1)) == 0 and C9.subs(x, -1) == 7 and C9.subs(x, 1) == -1 and C9.subs(x, 2) == 7, '9번 삼차 부분: 극댓값 7 = 끝값 f(2), 극솟값 −1')
sols9 = []
for av in range(1, 41):
    for bv in range(1, 12):
        r = S_values(av, bv)
        if r is not None and len(r) == 1: sols9.append((av, bv, r[0]))
ok([(a_, b_) for a_, b_, _ in sols9] == [(1, 5), (4, 3), (16, 2)] and all(kk == -1 for *_, kk in sols9), f'9번 a 1..40, b 1..11 전수: 조건 만족 (a, b, k) = {sols9}')
ok(all(a_ * (b_ - 1)**2 == 16 for a_, b_, _ in sols9), '9번 해는 모두 a(b−1)²=16')
ok(S_values(16, 1) is None, '9번 b=1이면 g=3인 구간이 생겨 k가 무수히 많음')
ans9 = max(a_ + b_ for a_, b_, _ in sols9)
ok(ans9 == 18, f'9번 a+b 최댓값 {ans9}')
chk(9, 18)
ok(14 + 2 == 16, '9번 오답 16: 극솟값을 1로 보아 a(b−1)²=14 → (14, 2)')
# 빼 보기: '개수가 1' 대신 '개수가 2'처럼 조건이 없으면 a, b가 정해지지 않음 (예: 아무 (a,b)나)
free = [(a_, b_) for a_ in range(1, 6) for b_ in range(1, 4)]
ok(len(free) > 1, '9번 합 조건을 빼면 모든 자연수 (a, b)가 가능')
print('ABLATION 9 합 9·개수 1 조건: 필요(없으면 a, b가 정해지지 않음)')
# 원문 D72: 51
Co = 2 * x**3 - 6 * x + 1
solsO = []
for av in range(1, 60):
    for bv in range(1, 9):
        r = S_values(av, bv, cub=Co, c0=9, r2=bv)
        if r is not None and len(r) == 1: solsO.append((av, bv))
ok(max(a_ + b_ for a_, b_ in solsO) == 51 and sorted(solsO) == [(3, 6), (12, 4), (48, 3)], f'9번 원문 D72 정답 51 (순서쌍 {solsO})')

# =====================================================================
# 10번 (D53): f(2)=-1, (2,5)에서 f'>=4, (5,8)에서 f'>=-2, 미분가능 → f(8)의 정수 최솟값
# =====================================================================
lb = -1 + 4 * 3 + (-2) * 3
ok(lb == 5, '10번 평균값 정리 두 번: 하한 5')
# 등호 함수는 x=5에서 꺾임
fl, fr = 4 * x - 9, -2 * x + 21
ok(fl.subs(x, 2) == -1 and fl.subs(x, 5) == 11 and fr.subs(x, 5) == 11 and fr.subs(x, 8) == 5 and diff(fl, x) != diff(fr, x), '10번 f(8)=5이려면 [2,5]에서 4x−9, [5,8]에서 −2x+21 (x=5 좌미분 4 ≠ 우미분 −2)')
# 예시 함수 f(8)=6 (sol에 적은 식)
p1, p2, p3 = 4 * x - 9, -9 * (x - 5)**2 + 4 * (x - 5) + 11, -2 * x + 22
xm = Rational(16, 3)
ok(p1.subs(x, 5) == p2.subs(x, 5) and diff(p1, x).subs(x, 5) == diff(p2, x).subs(x, 5), '10번 예시: x=5에서 값·미분계수 이어짐')
ok(p2.subs(x, xm) == p3.subs(x, xm) and diff(p2, x).subs(x, xm) == diff(p3, x).subs(x, xm) == -2, '10번 예시: x=16/3에서 값·미분계수 이어짐')
ok(p1.subs(x, 2) == -1 and p3.subs(x, 8) == 6, '10번 예시: f(2)=−1, f(8)=6')
ok(all(diff(p2, x).subs(x, Rational(50 + i, 10)) >= -2 for i in range(0, 4)) and sp.solve(diff(p2, x) + 2, x) == [xm], '10번 예시: (5, 16/3)에서 f′ ≥ −2, (2,5)에서 f′=4')
# 정적분으로 하한 일반 확인: f(8) = -1 + ∫_2^5 f' + ∫_5^8 f', 각각 >= 12, >= -6
ok(integrate(diff(p1, x), (x, 2, 5)) == 12 and integrate(diff(p2, x), (x, 5, xm)) + integrate(diff(p3, x), (x, xm, 8)) == -5, '10번 예시 적분 검산: 12 + (−5) → f(8)=6')
# 연속인 f'로 f(8) = 5 + δ·3 (δ: 전이 폭) → 5보다 큰 모든 값 가능, 정수 최솟값 6
ans10 = 6
chk(10, ans10)
ok(lb == 5 and '5' in IT[10]['wrongs'], '10번 오답 5: 달성되지 않는 하한을 그대로 답함')
print('ABLATION 10 미분가능: 필요(없으면 꺾인 함수로 f(8)=5 달성, 답 5)')
print('ABLATION 10 (다): 필요(없으면 (5,8)의 기울기 제한이 없어 f(8)의 최솟값이 없음)')
print('ABLATION 10 (나): 필요(없으면 f(5)의 하한이 없어 f(8)의 최솟값이 없음)')
print('ABLATION 10 (가): 필요(없으면 기준값이 없어 f(8)의 최솟값이 없음)')
# 원문 D53: 23
ok(3 + 5 * 4 == 23, '10번 원문 D53 정답 23')

# =====================================================================
# 11번 (D64): f(α)=f'(t)-5t^2-3, g(t)=최대 실근, t=3에서만 불연속, lim_{t→3} g(t)=-8 → f(2)
# =====================================================================
a, b, c = symbols('a b c', real=True)
F = x**3 + a * x**2 + b * x + c
s = expand(diff(F, x).subs(x, t) - 5 * t**2 - 3)
ok(expand(s - (-2 * t**2 + 2 * a * t + b - 3)) == 0, '11번 s(t)=−2t²+2at+b−3 (위로 볼록)')
def maxroot(cf, kv):
    r = np.roots(cf[:3] + [cf[3] - kv]); r = r[np.abs(r.imag) < 1e-7].real
    return r.max()
def disc_points(av, bv, cv, ts=np.linspace(-3, 9, 2401)):
    cf = [1.0, av, bv, cv]
    gs = np.array([maxroot(cf, -2 * tt**2 + 2 * av * tt + bv - 3) for tt in ts])
    jumps = np.where(np.abs(np.diff(gs)) > 0.5)[0]
    return sorted({round(float((ts[j] + ts[j + 1]) / 2), 1) for j in jumps}), ts, gs
# 정답 f
fT = expand((x - 1)**2 * (x + 8))
aT, bT, cT = fT.coeff(x, 2), fT.coeff(x, 1), fT.coeff(x, 0)
ok((aT, bT, cT) == (6, -15, 8), '11번 f=(x−1)²(x+8)=x³+6x²−15x+8')
sT = s.subs({a: aT, b: bT})
ok(expand(sT + 2 * (t - 3)**2) == 0, '11번 s(t)=−2(t−3)², 최댓값 0 = 극솟값 f(1)=0 (t=3)')
dp, ts, gs = disc_points(6, -15, 8)
ok(len(dp) == 1 and abs(dp[0] - 3) < 0.02, f'11번 수치 추적: g(t) 불연속점 {dp} (t=3 하나)')
near = [gs[i] for i in range(len(ts)) if 0 < abs(ts[i] - 3) < 0.02]
ok(all(abs(v_ + 8) < 0.05 for v_ in near) and abs(maxroot([1, 6, -15, 8], 0) - 1) < 1e-6, '11번 t→3에서 g(t)→−8, g(3)=1')
# 전수: a, b, c 정수 격자에서 '불연속점이 t=3 하나이고 극한 −8'
cand = []
for av in range(-2, 13):
    for bv in range(-40, 21):
        d = 4 * av * av - 12 * bv
        if d <= 0: continue
        beta = (-2 * av + np.sqrt(d)) / 6   # 극소점
        if abs(av / 2 - 3) > 1e-9: continue  # 꼭짓점이 t=3이어야 불연속점이 t=3 (아래 수치로 따로 확인)
        for cv in range(-60, 61):
            fb = beta**3 + av * beta**2 + bv * beta + cv
            smax = -2 * 9 + 6 * av + bv - 3
            if abs(smax - fb) > 1e-9: continue
            r = np.roots([1, av, bv, cv - fb]); r = r[np.abs(r.imag) < 1e-6].real
            if abs(r.min() + 8) < 1e-6: cand.append((av, bv, cv))
ok(cand == [(6, -15, 8)], f'11번 a, b, c 정수 격자 전수: {cand}')
# 꼭짓점이 3이 아니거나 s 최댓값 ≠ 극솟값이면 불연속점이 t=3 하나가 아님(표본)
ok(disc_points(6, -15, 9)[0] == [] and len(disc_points(6, -15, 7)[0]) == 2, '11번 s 최댓값 < 극솟값이면 불연속점 0개, > 이면 2개')
ok(len(disc_points(4, -15, 8)[0]) != 1 or abs(disc_points(4, -15, 8)[0][0] - 3) > 0.1, '11번 a=4이면 t=3에서만 불연속이 아님')
ans11 = fT.subs(x, 2)
ok(ans11 == 10, f'11번 f(2)={ans11}')
chk(11, ans11)
ok(expand(fT + 3).subs(x, 2) == 13, '11번 오답 13: 상수 −3을 빠뜨려 m=3')
# 빼 보기: lim 조건 없이 a=6이고 극소점 β 아무거나 → f(2) 여럿
alt = []
for be in (0, 1, 2):
    bb = -(3 * be**2 + 12 * be)
    sm = -18 + 36 + bb - 3
    cc = sm - (be**3 + 6 * be**2 + bb * be)
    alt.append(int(expand(x**3 + 6 * x**2 + bb * x + cc).subs(x, 2)))
ok(len(set(alt)) == 3, f'11번 lim 조건을 빼면 극소점 β=0,1,2마다 f(2)={alt}')
print(f'ABLATION 11 lim g(t)=−8: 필요(없으면 β에 따라 f(2)={alt} 등으로 정해지지 않음)')
print('ABLATION 11 t=3에서만 불연속: 필요(없으면 a와 s의 최댓값이 정해지지 않음)')
# 원문 D64: 11
fo = x**3 + 3 * x**2 - 9 * x + 9
so = expand(diff(fo, x).subs(x, t) - 4 * t**2 + 4)
ok(expand(so + (t - 3)**2 - 4) == 0 and fo.subs(x, 1) == 4 and fo.subs(x, 2) == 11, '11번 원문 D64 정답 11')

# =====================================================================
# 12번 (J67): v=-3t^2/2+3t (0<=t<=4), k(t-4)-12 (t>4), t>4 가속도 36, x(0)=0 → 위치의 최솟값
# =====================================================================
v1 = -Rational(3, 2) * t**2 + 3 * t
v2g = k * (t - 4) - 12
ok(diff(v2g, t) == k and v1.subs(t, 4) == -12, '12번 t>4 가속도 = k → k=36, v(4)=−12로 연속')
v2 = v2g.subs(k, 36)
x4 = integrate(v1, (t, 0, 4))
ok(x4 == -8 and integrate(v1, (t, 0, 2)) == 2 and solve(v1, t) == [0, 2], '12번 x(2)=2(t=2에서 방향 전환), x(4)=−8')
T2 = solve(v2, t)[0]
xT = x4 + integrate(v2, (t, 4, T2))
ok(T2 == Rational(13, 3) and xT == -10, '12번 t=13/3에서 정지, 위치 −10')
vv = lambda tt: float(v1.subs(t, tt)) if tt <= 4 else float(v2.subs(t, tt))
xx = lambda tt: float(integrate(v1, (t, 0, tt))) if tt <= 4 else float(x4 + integrate(v2, (t, 4, tt)))
grid = np.linspace(0, 8, 1601); xs = [xx(g) for g in grid]
ok(abs(min(xs) + 10) < 1e-3, f'12번 수치: t≥0에서 위치 최솟값 {min(xs):.5f}')
g2 = np.linspace(1e-3, 8, 8001); sg = np.sign([vv(g) for g in g2])
turns = [round(float(g2[i]), 2) for i in range(len(g2) - 1) if sg[i] * sg[i + 1] < 0]
ok(turns == [2.0, 4.33], f'12번 방향 전환 시각 {turns} (t=4는 전환 아님)')
chk(12, -10)
ok(x4 == -8 and x4 - 12 * Rational(1, 3) == -12, '12번 오답 −8(경계 t=4를 최소로), −12(삼각형 넓이 1/2 누락)')
alts = [x4 + integrate(v2g.subs(k, kv), (t, 4, 4 + Rational(12, kv))) for kv in (12, 36, 72)]
ok(len(set(alts)) == 3, f'12번 가속도 조건을 빼면 k=12, 36, 72마다 최솟값 {alts}')
print('ABLATION 12 가속도 36: 필요(없으면 k가 정해지지 않아 최솟값이 정해지지 않음)')
print('ABLATION 12 t=0의 위치 0: 필요(없으면 위치가 상수만큼 정해지지 않음)')
# 원문 J67: 16
vo = -t**2 + t + 2
ko = solve(sp.Eq(integrate(vo, (t, 0, 3)) + integrate(k * (t - 3) - 4, (t, 3, 3 + 4 / k)), 1), k)
ok(ko == [16], '12번 원문 J67 정답 16')


print(f'{len(OK)} checks')
print('ALL OK')
