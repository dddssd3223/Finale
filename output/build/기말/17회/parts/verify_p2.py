# -*- coding: utf-8 -*-
# p2.py (17회 5·6·7·8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(일반형 전수) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, factor, Poly
x, a, C, k = symbols('x a C k', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 4, 6: 1, 7: 3, 8: 1}                                      # 분담표 정답 목표 그대로
REF = {5: 'M45 학교식_예상 1', 6: 'I14 학교식_예상 1', 7: 'I32 학교식_예상 1', 8: 'D35 결합 1'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[n]['key'] for n in (5, 6, 7, 8)] == ['M45', 'I14', 'I32', 'D35']
for n, it in IT.items():
    assert it['db_ref'] == REF[n] and it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐')
    assert it['ops'] and all(o in OPS for o in it['ops'])
    if n in (5, 6, 7): assert COEF & set(it['ops']), n               # 계수 ● 자리
    assert '함정 추가' not in it['vtype'] and it['level'] == '중'
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src', 'body', 'precedent'):
        assert it[f]
    assert 'class="fig"' not in it['body'] and 'bogi' not in it          # 그림·보기형 없음
    assert ('cond' in it) == (n in (7, 8))                              # 상자는 원문대로(I32·D35만 상자)
    full = it['body'] + ''.join(v for _, v in it.get('cond', []))
    assert '<br' not in full and '<div' not in full and '\n' not in full   # 들여쓴 줄·강제 줄바꿈 금지
    for w in it['wrongs']:
        assert f'{CIRC[it["choices"].index(w)]} \\({w}\\)' in it['wrong'], (n, w)
    assert 'log' not in full and '이러한' not in full and '이와 같은' not in full and '역함수' not in full and '합은?' not in full
    for mm in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', full, re.S):
        assert '<' not in ''.join(mm) and '>' not in ''.join(mm), (n, mm)
# 같은 쪽(5–8) 넓이·수직선 운동은 하나 이하
assert sum('넓이' in IT[n]['body'] for n in IT) <= 1 and not any('수직선' in IT[n]['body'] or '속도' in IT[n]['body'] for n in IT)

def num(s_):
    s_ = re.sub(r'\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', r'(\1)/(\2)', s_)
    return nsimplify(sp.sympify(s_))

D1 = []
def chk(no, val, wrongs):
    it = IT[no]; chv = [num(c_) for c_ in it['choices']]; ws = [num(w) for w in it['wrongs']]
    dd = {chv[i + 1] - chv[i] for i in range(4)}
    good = (it['ans'] == WANT[no] and nsimplify(val) == chv[it['ans'] - 1] and len(set(chv)) == 5 and len(dd) == 1 and 0 not in dd
            and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w != nsimplify(val) for w in ws))
    print(f'{no}번: 계산 {val}, 선지 {chv[it["ans"] - 1]} (위치 {it["ans"]}), 공차 {chv[1] - chv[0]}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good
    if dd == {1}: D1.append(no)
    full = it['body'] + ''.join(v for _, v in it.get('cond', []))
    nums = {nsimplify(v) for v in re.findall(r'(?<![\w^{])\d+', full)}   # 정답이 본문에 나온 수와 같지 않음
    assert abs(nsimplify(val)) not in nums, (no, val)

def nroots(poly):
    return sorted(set(sp.real_roots(Poly(poly, x))))

def ext(fx, lo, hi):
    cs = [lo, hi] + [r for r in nroots(diff(fx, x)) if lo <= r <= hi]
    vs = [fx.subs(x, c_) for c_ in cs]
    return max(vs), min(vs)

# ===== 원문 풀이 =====
fM = 2*x**3 + 3*x**2 - 12*x - 8
M_, m_ = ext(fM, -2, 2); assert max(M_, -m_) == 15                       # M45: 15
cs_ = symbols('c0:6'); fI = sum(cs_[i]*x**i for i in range(6))
P = 3*x**4 - 4*x**2
eqs = Poly(expand(x*fI - integrate(fI.subs(x, sp.Symbol('t')), (sp.Symbol('t'), 2, x)) - P), x).all_coeffs()
sI = solve(eqs, cs_, dict=True); assert len(sI) == 1 and fI.subs(sI[0]).subs(x, 3) == 84   # I14: 84
# I32: 27/2 (아래 7번 일반형 풀이 함수로)
# D35: 30
fD = x**3 - 3*x**2 - 9*x + C; assert expand(diff(fD, x) - 3*(x - 3)*(x + 1)) == 0
CD = solve(fD.subs(x, 3) + 2, C)[0]; assert fD.subs({C: CD, x: -1}) == 30

# ===== 5번 =====
f5 = 2*x**3 - 3*x**2 - 12*x + a
assert expand(diff(f5, x) - 6*(x - 2)*(x + 1)) == 0
a5 = solve(f5.subs(x, -1) - 16, a); assert a5 == [9]                     # 극댓값은 x=-1 하나뿐
g5 = f5.subs(a, 9)
M5, m5 = ext(g5, -1, 3); assert (M5, m5) == (16, -11)
# k 전수: -k<=g<=2k 가 [-1,3]에서 성립하는 최소 양수 k (0.01 간격 + 정확값)
def ok5(kk, gg=g5, lo=-1, hi=3, up=2):
    Mx, mn = ext(gg, lo, hi); return -kk <= mn and Mx <= up*kk
ks = [R(j, 100) for j in range(1, 3001) if ok5(R(j, 100))]
ans5 = min(ks); assert ans5 == 11 and not ok5(11 - R(1, 1000))
w5 = R(M5, 2); assert w5 == 8                                            # 위쪽(16 ≤ 2k)만 봄
chk(5, ans5, [w5])
print('ABLATION 5 비대칭 2k: 필요(대칭 -k≤f≤k이면', max(M5, -m5), ')'); assert max(M5, -m5) != 11
a_alt = 5; print('ABLATION 5 극댓값 16: 필요(극댓값 12이면 a=5, k=', min(R(j, 100) for j in range(1, 3001) if ok5(R(j, 100), f5.subs(a, a_alt))), ')')
assert min(R(j, 100) for j in range(1, 3001) if ok5(R(j, 100), f5.subs(a, a_alt))) != 11
k_wide = min(R(j, 10) for j in range(1, 400) if ok5(R(j, 10), g5, -3, 3)); print('ABLATION 5 구간 왼끝 -1: 필요(-3이면', k_wide, '; 구간을 빼면 삼차함수라 k가 없음)'); assert k_wide != 11
k_r = min(R(j, 10) for j in range(1, 400) if ok5(R(j, 10), g5, -1, 4)); print('ABLATION 5 구간 오른끝 3: 필요(4이면', k_r, ')'); assert k_r != 11

# ===== 6번 =====
t = sp.Symbol('t')
P6 = 3*x**4 + 4*x**3 - 12*x**2
f6 = sum(cs_[i]*x**i for i in range(6))                                  # 5차 이하 일반형 전수
eq6 = Poly(expand(x*f6 - integrate(f6.subs(x, t), (t, 0, x)) - P6), x).all_coeffs()
s6 = solve(eq6, cs_, dict=True); assert len(s6) == 1
F6g = expand(f6.subs(s6[0]))
free6 = F6g.free_symbols - {x}; assert len(free6) == 1                    # 항등식만으로는 상수 하나가 남음(아래끝 0 대입 0=0)
C6 = free6.pop(); assert expand(F6g - C6 - (4*x**3 + 6*x**2 - 24*x)) == 0
assert expand(diff(F6g, x) - 12*(x + 2)*(x - 1)) == 0
tan0 = (diff(F6g, x).subs(x, -1)*(0 + 1) + F6g.subs(x, -1))               # 접선의 x=0에서의 값
sC = solve(tan0, C6); assert sC == [-2]
F6 = F6g.subs(C6, -2)
ans6 = F6.subs(x, 1); assert ans6 == -16 and F6.subs(x, -2) > ans6        # x=1 극소(유일한 극소)
w6 = F6g.subs(C6, 0).subs(x, 1); assert w6 == -14                         # 원문 습관 C=0
chk(6, ans6, [w6])
print('ABLATION 6 접선 조건: 필요(빼면 상수', C6, '가 남아 극솟값이 정해지지 않음)')
print('ABLATION 6 항등식: 필요(빼면 f의 꼴이 정해지지 않음)')
for tt in (-2, 2):
    cc = solve(diff(F6g, x).subs(x, tt)*(0 - tt) + F6g.subs(x, tt), C6)[0]
    print(f'ABLATION 6 접점 x=-1: 필요(x={tt}이면 극솟값 {F6g.subs(C6, cc).subs(x, 1)})'); assert F6g.subs(C6, cc).subs(x, 1) != -16

# ===== 7번 =====
def solve_I32(lin_coef, left_coef, pt=1, ask=2):
    """(가) ∫f'=g'+∫(lin_coef·x)dx, (나) left_coef·∫f = xg-∫g, f(pt)=g(pt). 4차 이하 일반형 전수, g(ask)의 값 집합"""
    fc = symbols('f0:5'); gc = symbols('g0:6'); c = sp.Symbol('cc')
    ff = sum(fc[i]*x**i for i in range(5)); gg = sum(gc[i]*x**i for i in range(6))
    e1 = Poly(expand(ff - diff(gg, x) - R(lin_coef, 2)*x**2 - c), x).all_coeffs()        # (가) 미분꼴: f=g'+…+c
    e2 = Poly(expand(left_coef*ff - x*diff(gg, x)), x).all_coeffs()                          # (나) 미분: k·f = xg'
    e3 = [ff.subs(x, pt) - gg.subs(x, pt)]
    sols = solve(e1 + e2 + e3, list(fc) + list(gc) + [c], dict=True)
    vals = {sp.simplify(gg.subs(x, ask).subs(s_)) for s_ in sols}
    return vals
assert solve_I32(6, 1) == {R(27, 2)}                                     # I32 원문: 27/2
v7 = solve_I32(2, 2); assert len(v7) == 1                                # 유일
ans7 = v7.pop(); assert ans7 == 10
w7 = (x**2 + 4*x).subs(x, 2); assert w7 == 12                            # D 누락
chk(7, ans7, [w7])
print('ABLATION 7 (나)의 계수 2: 일함(빼면', solve_I32(2, 1), ')'); assert solve_I32(2, 1) != {10}
print('ABLATION 7 (가)의 2x: 일함(4x이면', solve_I32(4, 2), ')'); assert solve_I32(4, 2) != {10}
fc = symbols('f0:5'); gc = symbols('g0:6'); c = sp.Symbol('cc')
ff = sum(fc[i]*x**i for i in range(5)); gg = sum(gc[i]*x**i for i in range(6))
e1 = Poly(expand(ff - diff(gg, x) - x**2 - c), x).all_coeffs(); e2 = Poly(expand(2*ff - x*diff(gg, x)), x).all_coeffs()
sfree = solve(e1 + e2, list(fc) + list(gc) + [c], dict=True)
print('ABLATION 7 f(1)=g(1): 필요(빼면 g(2)에 자유 상수', gg.subs(x, 2).subs(sfree[0]).free_symbols, ')')
assert gg.subs(x, 2).subs(sfree[0]).free_symbols

# ===== 8번 =====
c8, p8, q8 = symbols('c8 p8 q8', real=True)
def dec_interval(fp):
    """f'≤0인 최대 닫힌구간(유계일 때) — f' 근 사이 부호 확인"""
    rs = nroots(fp)
    if len(rs) != 2: return None
    mid = (rs[0] + rs[1]) / 2
    return (rs[0], rs[1]) if fp.subs(x, mid) < 0 and fp.subs(x, rs[1] + 1) > 0 and fp.subs(x, rs[0] - 1) > 0 else None
# (나)+a,b 조건: f'의 근이 -1, 1이고 그 사이에서 음수 → f'=3c(x²-1), c>0. 음수 c는 감소 구간이 유계가 아님
for cc in (R(1), R(4), R(-4)):
    print('  c =', cc, '감소 구간', dec_interval(3*cc*(x**2 - 1)))
assert dec_interval(3*4*(x**2 - 1)) == (-1, 1) and dec_interval(-12*(x**2 - 1)) is None
f8 = c8*(x**3 - 3*x) + C
diff8 = sp.simplify(f8.subs(x, -1) - f8.subs(x, 1)); c_ = solve(diff8 - 16, c8); assert c_ == [4]
F8 = f8.subs(c8, 4)
for CC in (-5, 0, 7):                                                    # 적분상수와 무관
    G = F8.subs(C, CC); mm = G.subs(x, 1)
    rs = nroots(G - mm); assert rs == [-2, 1]
    A = integrate(G - mm, (x, -2, 1)); assert A == 27 and all((G - mm).subs(x, R(j, 10)) >= 0 for j in range(-20, 11))
ans8 = 27
w8 = 4*R(3**3, 6); assert w8 == 18                                       # 포물선 넓이 공식 오용
chk(8, ans8, [w8])
for D_ in (8, 32):
    cD = solve(diff8 - D_, c8)[0]; AD = integrate(f8.subs(c8, cD) - f8.subs({c8: cD, x: 1}), (x, -2, 1))
    print(f'ABLATION 8 (가) 차 16: 필요(차 {D_}이면 넓이 {AD})'); assert AD != 27
fw = (x**3 - 3*x**2 - 9*x)                                                # b 최댓값 3이면(원문 구간)
cW = solve(sp.simplify(fw.subs(x, -1) - fw.subs(x, 3))*c8 - 16, c8)[0]
AW = integrate(cW*(fw - fw.subs(x, 3)), (x, -3, 3)); print('ABLATION 8 b의 최댓값 1: 필요(3이면 넓이', AW, ')'); assert AW != 27
print('ABLATION 8 (나): 필요(빼면 극점 위치·간격이 정해지지 않아 넓이가 정해지지 않음)')

assert [IT[n]['ans'] for n in (5, 6, 7, 8)] == [4, 1, 3, 1]
assert len(D1) >= 2, D1                                                  # 공차 1 둘 이상
print('공차 1 문항:', D1)
print('ALL OK')
