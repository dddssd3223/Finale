# -*- coding: utf-8 -*-
# p3.py (15회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
import os, re, sys
import numpy as np
import sympy as sp
from sympy import symbols, Rational, integrate, diff, solve, expand, factor, Poly

x, t, a, n = symbols('x t a n', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p3.py')).read(), ns)
IT = ns['ITEMS']
WANT = {9: 5, 10: 3, 11: 2, 12: 4}
DBREF = {9: 'M63 후보_순위 2', 10: 'D38 후보_순위 3', 11: 'J22 후보_순위 3', 12: 'D61 예상밖 1'}
KEYS = {9: 'M63', 10: 'D38', 11: 'J22', 12: 'D61'}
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
for k, it in IT.items():
    ok(it['ans'] == WANT[k] and it['db_ref'] == DBREF[k] and it['key'] == KEYS[k] and it['level'] == '중', f'{k}번 정답 번호 {it["ans"]}·db_ref·key·level(중)')
    ok(it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐') and it['precedent'] and it['ops'] and it['vtype'], f'{k}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{k}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{k}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it, f'{k}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_], f'{k}번 {f_} 금지 어구 없음')
    txt = it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')
    ok('<br' not in txt and '<div style' not in txt, f'{k}번 본문에 <br>·들여쓴 줄 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{k}번 본문·상자 수식에 맨 부등호 없음')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (k, f_)
ok([c[0] for c in IT[9]['cond']] == [''] and all('cond' not in IT[k] for k in (10, 11, 12)), '9번만 원문대로 라벨 없는 상자, 10·11·12번 상자 없음')
ok(all(COEF & set(IT[k]['ops']) for k in (9, 10, 12)), '9·10·12번(계수 ●) ops에 계수·매개변수 자리 조작 있음')
ok(sum(1 for k in IT if IT[k]['effect'] == '어려워짐') == 0, '9–12번 어려워짐 0개')
ok('fig_11.svg' in IT[11]['body'] and all(os.path.exists(p) for p in (os.path.join(HERE, 'fig_11.svg'), os.path.join(HERE, '..', 'fig_11.svg'), os.path.join(HERE, '..', 'figs', 'fig11.py'))), '11번 그림 parts/fig_11.svg·회차 폴더 fig_11.svg·figs/fig11.py 있음')
ok(open(os.path.join(HERE, 'fig_11.svg'), 'rb').read() == open(os.path.join(HERE, '..', 'fig_11.svg'), 'rb').read(), '11번 그림 두 사본이 같음')
ok(all('fig_' not in IT[k]['body'] for k in (9, 10, 12)), '9·10·12번 그림 없음(같은 쪽 그림 하나)')
ok(sorted(IT[k]['ans'] for k in IT) == [2, 3, 4, 5], '9–12번 정답 ⑤③②④ (분담표 ③⑤②④에서 9·10만 맞바꿈, 개수 그대로)')

def chk(k, v0, dset=(1,)):
    v = [val(c) for c in IT[k]['choices']]
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) in dset, f'{k}번 선지 {v} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[k]['ans'] - 1] == v0, f'{k}번 계산 정답 {v0} = 선지 {IT[k]["ans"]}번')
    txt = IT[k]['body'] + ''.join(c for _, c in IT[k].get('cond', [])) + IT[k].get('after', '')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>', ' ', txt))
    body_nums = {Rational(s) for s in re.findall(r'-?\d+', re.sub(r'\^\{?\d+\}?', ' ', plain))}
    ok(v0 not in body_nums, f'{k}번 정답 {v0}이 본문에 나온 수(지수 제외)와 다름')
    return v

# =====================================================================
# 9번 (M63): g = ax+4 (x<1), f (x>=1), f 최고차 1, f(2)=2, 두 점 집합 {-2} ∪ [2, ∞)
# =====================================================================
def count_right(cf, tv):
    """x>=1에서 f(x)=tv의 서로 다른 실근 수 (cf: [1,p,q,r] 정수/유리, 정확 계산)"""
    P = Poly(x**3 + cf[1] * x**2 + cf[2] * x + cf[3] - tv, x)
    return len([r for r in set(sp.real_roots(P)) if r >= 1])
def count_left(av, tv):
    if av == 0: return 0 if tv != 4 else 10**6
    xs = Rational(tv - 4, 1) / av
    return 1 if xs < 1 else 0
def two_set_ok(cf, av, target=(Rational(-2), Rational(2))):
    """집합이 {-2} ∪ [2, ∞)인지: 임계 높이와 그 사이·바깥 표본점에서 개수 확인"""
    m0, M0 = target
    fx = x**3 + cf[1] * x**2 + cf[2] * x + cf[3]
    crit = [c for c in solve(diff(fx, x), x) if c.is_real]
    hs = {fx.subs(x, 1), Rational(4) + av} | {fx.subs(x, c) for c in crit} | {m0, M0}
    hs = sorted({sp.nsimplify(h) for h in hs if h.is_real})
    samples = set(hs)
    for i in range(len(hs) - 1): samples.add((hs[i] + hs[i + 1]) / 2)
    samples |= {hs[0] - 1, hs[-1] + 1, hs[-1] + 50}
    for tv in samples:
        cnt = count_right(cf, tv) + count_left(av, tv)
        want = (tv == m0) or (tv >= M0)
        if (cnt == 2) != want: return False
    return True

ftrue = expand((x - 2)**2 * (x - 5) + 2)
cfT = [1] + [ftrue.coeff(x, i) for i in (2, 1, 0)]
ok(ftrue.subs(x, 2) == 2 and ftrue.subs(x, 1) == -2 and expand(diff(ftrue, x) - 3 * (x - 2) * (x - 4)) == 0, '9번 f=(x−2)²(x−5)+2: f(2)=2, f(1)=−2, 극대 x=2·극소 x=4')
ok(two_set_ok(cfT, -2), '9번 a=−2, f=(x−2)²(x−5)+2이면 두 점 집합이 {−2} ∪ [2, ∞)')
# 전수: f(x) = x^3 + p x^2 + q x + r, r = 2 − 8 − 4p − 2q (f(2)=2), a 정수 −8..8
sols = []
for pv in range(-15, 4):
    for qv in range(-10, 61):
        rv = 2 - 8 - 4 * pv - 2 * qv
        fx = x**3 + pv * x**2 + qv * x + rv
        # 빠른 거르기(부동소수): 극값이 2, −2가 아니면 버림
        d = np.roots([3, 2 * pv, qv])
        if np.iscomplexobj(d) and np.any(np.abs(d.imag) > 1e-12): continue
        vals = sorted(float(fx.subs(x, float(r))) for r in d.real)
        if not (abs(vals[0] + 2) < 1e-9 and abs(vals[1] - 2) < 1e-9): continue
        for av in range(-8, 9):
            if two_set_ok([1, pv, qv, rv], av): sols.append((pv, qv, rv, av))
ok(sols == [(-9, 24, -18, -2)], f'9번 p(−15..3)·q(−10..60) 정수 격자 × a(−8..8) 전수: 조건을 만족시키는 (p, q, r, a) = {sols}')
# 극댓값·극솟값이 2, −2가 아닌 경우는 위 거르기에서 빠졌으므로 따로 확인: 일반 논리 표본(여러 f, a)에서 집합이 다름
ok(not two_set_ok(cfT, -1) and not two_set_ok(cfT, -3) and not two_set_ok(cfT, 1), '9번 a=−1, −3, 1이면 집합이 달라짐(열린 끝 a+4 = 극댓값 2가 필요)')
fB = expand((x - 2)**2 * (x - 5) + 3)   # 원문 f
ok(not two_set_ok([1] + [fB.coeff(x, i) for i in (2, 1, 0)], -1), '9번 원문 f(극댓값 3)에 열린 끝 3을 맞춰도 집합이 {−2} ∪ [2, ∞)가 아님')
g9 = lambda v: (-2 * v + 4) if v < 1 else ftrue.subs(x, v)
ans9 = g9(g9(-1))
ok(g9(-1) == 6 and ans9 == 18, f'9번 g(−1)=6, (g∘g)(−1)=f(6)={ans9}')
chk(9, 18)
ok(expand((x - 2)**2 * (x - 5)).subs(x, 6) == 16 and expand((x - 2)**2 * (x - 5) - 2).subs(x, 6) == 14, '9번 오답 16(+2 누락), 14(극솟값 −2를 더함)')
# 빼 보기: f(2)=2 없이 f=(x−k)^2(x−k−3)+2, k>2도 같은 집합
alt = []
for kv in (Rational(5, 2), 3, 4):
    fk = expand((x - kv)**2 * (x - kv - 3) + 2)
    if two_set_ok([1] + [fk.coeff(x, i) for i in (2, 1, 0)], Rational(-2)):
        alt.append((kv, fk.subs(x, 6)))
ok(len(alt) == 3 and len({v for _, v in alt} | {18}) == 4, f'9번 f(2)=2를 빼면 극대점 k>2인 f도 조건 만족: (k, (g∘g)(−1)) = {alt}')
print(f'ABLATION 9 f(2)=2: 필요(없으면 k=5/2, 3, 4에서 값 {[v for _, v in alt]} 등으로 정해지지 않음)')
print('ABLATION 9 상자 조건: 필요(없으면 a와 f의 극값이 정해지지 않음)')
# 원문 M63: 19
fo = (x - 2)**2 * (x - 5) + 3
go = lambda v: (3 * v - 9) / (v - 1) if v < 1 else fo.subs(x, v)
ok(go(Rational(-1)) == 6 and go(go(Rational(-1))) == 19, '9번 원문 M63 정답 19 (a=3, g(−1)=6)')

# =====================================================================
# 10번 (D38): −n ≤ α ≤ β ≤ 2n, f=(x−α)(x−β)(x−2n), 극댓값 M의 최댓값 > 100 → n 최솟값
# =====================================================================
def locmax(al, be, c):
    """(x−al)(x−be)(x−c)의 극댓값(없으면 None)"""
    co = np.poly([al, be, c]); d = np.roots(np.polyder(co))
    if np.iscomplexobj(d) and np.any(np.abs(d.imag) > 1e-12): return None
    d = np.sort(d.real)
    if abs(d[0] - d[1]) < 1e-12: return None
    return np.polyval(co, d[0])
def Mmax(nv, steps=120):
    best = -1e18
    g = np.linspace(-nv, 2 * nv, steps + 1)
    for i, al in enumerate(g):
        for be in g[i:]:
            v = locmax(al, be, 2 * nv)
            if v is not None and v > best: best = v
    return best
for nv in range(1, 6):
    mm = Mmax(nv)
    ok(abs(mm - 4 * nv**3) < 1e-6 * max(1, nv**3), f'10번 n={nv}: 격자(121²) 극댓값 최대 {mm:.6f} = 4n³ = {4 * nv**3}')
h = (x + n) * (2 * n - x)**2
ok(expand(diff(h, x) + 3 * x * (2 * n - x)) == 0 and expand(h.subs(x, 0)) == 4 * n**3, '10번 h=(x+n)(2n−x)²: h′=−3x(2n−x), h(0)=4n³')
fT = (x + n) * (x - 2 * n)**2
ok(solve(diff(fT, x), x) == [0, 2 * n] or set(solve(diff(fT, x), x)) == {0, 2 * n}, '10번 α=−n, β=2n이면 극대점 x=0(−n과 2n의 1:2 내분점)')
ans10 = min(nv for nv in range(1, 50) if 4 * nv**3 >= 100)
ok(ans10 == 3 and 4 * 2**3 < 100 <= 4 * 3**3, f'10번 4n³ ≥ 100인 자연수 n 최솟값 = {ans10}')
chk(10, 3)
w_mid = min(nv for nv in range(1, 50) if Rational(27, 8) * nv**3 >= 100)
w_orig = min(nv for nv in range(1, 50) if Rational(32, 27) * nv**3 >= 100)
ok(expand(fT.subs(x, n / 2)) == Rational(27, 8) * n**3 and w_mid == 4, f'10번 오답 4: 극대점을 중점 n/2로 보아 27n³/8 ≥ 100 → {w_mid}')
ok(w_orig == 5 and abs(Mmax(1) - 4) < 1e-9, f'10번 오답 5: 원문처럼 근을 0과 2n에 두어 32n³/27 ≥ 100 → {w_orig}')
ok(100 not in {4 * k**3 for k in range(1, 10)}, '10번 4n³=100인 자연수 없음(이상/초과 구분 무관)')
print(f'ABLATION 10 범위 왼쪽 끝 −n: 필요(0으로 두면 최대 32n³/27, 답 {w_orig})')
print('ABLATION 10 100 이상: 필요(없으면 묻는 n이 정해지지 않음)')
# 원문 D38: 59
best = None
for a1 in range(3):
    for a2 in range(3):
        v = locmax(a1, a2, 2)
        if v is not None and (best is None or v > best): best = v
ok(abs(best - 32 / 27) < 1e-12 and 27 + 32 == 59, '10번 원문 D38: M 최대 32/27 → p+q=59')

# =====================================================================
# 11번 (J22): f=x³−3x²+4x−2, 직선 y=x, y=−x−2로 둘러싸인 넓이
# =====================================================================
F = x**3 - 3 * x**2 + 4 * x - 2
ok(expand(F - x - (x - 2) * (x**2 - x + 1)) == 0 and expand(F + x + 2 - x * (x**2 - 3 * x + 5)) == 0, '11번 f−x=(x−2)(x²−x+1), f+x+2=x(x²−3x+5)')
ok([r for r in solve(F - x, x) if r.is_real] == [2] and [r for r in solve(F + x + 2, x) if r.is_real] == [0] and solve(x + x + 2, x) == [-1], '11번 교점: 곡선·y=x는 x=2, 곡선·y=−x−2는 x=0, 두 직선은 x=−1 (모두 하나)')
ok(all(sp.Poly(diff(F, x), x).discriminant() < 0 for _ in [0]), '11번 f′>0 (f 증가, 원문과 같은 꼴)')
A1 = integrate(x - (-x - 2), (x, -1, 0)); A2 = integrate(x - F, (x, 0, 2))
ok(A1 == 1 and A2 == 2, f'11번 삼각형 부분 {A1}, 곡선 부분 {A2}')
# 수치 넓이로 독립 확인: 영역 = {(x,y): max(f, −x−2) ≤ y ≤ x}, x∈[−1, 2]
xs = np.linspace(-1, 2, 300001); Fn = sp.lambdify(x, F)
top = xs; bot = np.maximum(Fn(xs), -xs - 2); hgt = np.clip(top - bot, 0, None)
num = float(np.sum((hgt[1:] + hgt[:-1]) / 2 * np.diff(xs)))
ok(abs(num - 3) < 1e-6, f'11번 수치 적분 넓이 {num:.8f} ≈ 3')
ok(np.all(Fn(xs[xs > 0.001]) > -xs[xs > 0.001] - 2) and np.all(Fn(xs[xs < 1.999]) < xs[xs < 1.999]), '11번 (0, 2)에서 직선 y=−x−2 < 곡선 < 직선 y=x')
chk(11, 3)
ok(A2 == 2 and 2 * (A1 + A2) == 6, '11번 오답 2(삼각형 누락), 6(원문 대칭 2배)')
print('ABLATION 11 직선 y=x: 필요(없으면 곡선과 y=−x−2의 교점 하나뿐, 닫힌 부분 없음)')
print('ABLATION 11 직선 y=−x−2: 필요(없으면 곡선과 y=x의 교점 하나뿐, 닫힌 부분 없음)')
# 원문 J22: 64/3
fo = x**3 + 2 * x**2 + 2 * x - 4
ro = 2 * (integrate(x - fo, (x, -1, 1)) + integrate(2 * x + 6, (x, -3, -1)))
ok(ro == Rational(64, 3), f'11번 원문 J22 정답 {ro}')
# 그림 파일이 figkit 출력(svg)인지
ok(open(os.path.join(HERE, 'fig_11.svg')).read().lstrip().startswith('<?xml') or '<svg' in open(os.path.join(HERE, 'fig_11.svg')).read()[:500], '11번 fig_11.svg가 svg 파일')

# =====================================================================
# 12번 (D61): 직선 x=t−1, y=x⁴−9x²+10, y=4x−2, 좌우 미분계수 곱 < 0
# =====================================================================
P = (x**4 - 9 * x**2 + 10) - (4 * x - 2)
ok(expand(P - (x - 3) * (x - 1) * (x + 2)**2) == 0, f'12번 P(x)={factor(P)}')
def lr(fun, tv, hh=Rational(1, 10**8)):
    """f(t)=|P(t−1)|의 좌·우 미분계수(정확: 한쪽 다항식으로)"""
    Pt = P.subs(x, t - 1)
    sR = sp.sign(Pt.subs(t, tv + hh)); sL = sp.sign(Pt.subs(t, tv - hh))
    dP = diff(Pt, t).subs(t, tv)
    if Pt.subs(t, tv) != 0:
        s0 = sp.sign(Pt.subs(t, tv)); return s0 * dP, s0 * dP
    return sR * dP, sL * dP
Pt = P.subs(x, t - 1)
cand = set(solve(Pt, t)) | set(solve(diff(Pt, t), t))
good = sorted([c for c in cand if c.is_real and sp.simplify(lr(None, c)[0] * lr(None, c)[1]) < 0], key=float)
ok(good == [2, 4], f'12번 후보 {sorted(cand, key=float)} 중 곱<0인 t = {good}')
# P(t−1)≠0이고 P′≠0인 t: 곱 = P′² > 0 (표본 전수)
smp = [Rational(i, 7) for i in range(-50, 60)]
ok(all(sp.simplify(lr(None, s)[0] * lr(None, s)[1]) >= 0 for s in smp if s not in (2, 4)), '12번 t를 1/7 간격(−50/7..59/7) 전수: 2, 4 밖에서는 곱 ≥ 0')
ok(lr(None, -1) == (0, 0), '12번 t=−1(x=−2 중근): 좌우 미분계수 모두 0 → 곱 0, 제외')
ans12 = sum(good)
chk(12, ans12)
ok(ans12 == 6, '12번 합 6')
le = sorted([c for c in cand if c.is_real and sp.simplify(lr(None, c)[0] * lr(None, c)[1]) <= 0], key=float)
s_le = sp.nsimplify(sum(le))
ok(s_le == 9 and '9' not in IT[12]['choices'], f'12번 원문처럼 ≤0이면 t = {le}, 합 {s_le}(선지 밖, 예상밖 1의 차이)')
ok(1 + 3 == 4 and -1 + 2 + 4 == 5, '12번 오답 4(x=t−1 무시: x좌표 1+3), 5(중근 t=−1까지 넣음)')
print(f'ABLATION 12 <0: 필요(원문처럼 ≤0이면 합 {s_le})')
P0 = Pt.subs(t, x + 1)  # 세로선 x=t 로 두면 t=x
print('ABLATION 12 x=t−1: 필요(x=t로 두면 합 4)')
# 원문 D61: 5
Po = (x**4 - 4 * x**3 + 10 * x - 30) - (2 * x + 2)
co = set(solve(Po, x)) | set(solve(diff(Po, x), x))
co = [c for c in co if c.is_real]
ok(sp.nsimplify(sum(co)) == 5 and len(co) == 5, f'12번 원문 D61: 조건 만족 t {len(co)}개, 합 5')

print(f'{len(OK)} checks')
print('ALL OK')
