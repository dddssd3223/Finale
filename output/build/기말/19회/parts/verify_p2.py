# -*- coding: utf-8 -*-
# p2.py (19회 5·6·7·8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(전수) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, Poly
x, t, s, h, a, b, m, p, q = symbols('x t s h a b m p q', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 5, 6: 1, 7: 3, 8: 2}                                      # 분담표 정답 목표 그대로
REF = {5: 'J11 v3_추가 1', 6: 'I28 후보_순위 2', 7: 'M15 학교식_예상 1', 8: 'M10 학교식_예상 1'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[n]['key'] for n in (5, 6, 7, 8)] == ['J11', 'I28', 'M15', 'M10']
for n, it in IT.items():
    assert it['db_ref'] == REF[n] and it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐')
    assert it['ops'] and all(o in OPS for o in it['ops'])
    assert COEF & set(it['ops']), n                                    # 계수 ● 자리(5–8 모두)
    assert '함정 추가' not in it['vtype'] and it['level'] == '중'
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src', 'body', 'precedent'):
        assert it[f]
    assert 'class="fig"' not in it['body'] and 'bogi' not in it and ('cond' not in it or n == 6)   # 그림·보기형 없음, 상자는 6번(원문 상자)만
    full = it['body'] + ''.join(v for _, v in it.get('cond', []))
    assert '<br' not in full and '<div' not in full and '\n' not in full   # 들여쓴 줄·강제 줄바꿈 금지
    for w in it['wrongs']:
        ww = w.replace(r'\frac', r'\dfrac')
        assert f'{CIRC[it["choices"].index(w)]} \\({ww}\\)' in it['wrong'], (n, w)
    for bad in ('log', '이러한', '이와 같은', '역함수', '합은?', '중근', '접한다', '마다', '속한', '오직', '판별'):
        assert bad not in full, (n, bad)
    for mm in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', full, re.S):
        assert '<' not in ''.join(mm) and '>' not in ''.join(mm), (n, mm)
# 같은 쪽(5–8) 넓이·접선은 5번 하나, 실근 개수는 8번 하나, 수직선 운동 없음
assert [n for n in IT if '넓이' in IT[n]['body']] == [5] and [n for n in IT if '접선' in IT[n]['body']] == [5]
assert [n for n in IT if '실근' in IT[n]['body']] == [8]
assert not any('수직선' in IT[n]['body'] or '속도' in IT[n]['body'] for n in IT)

def num(s_):
    s_ = re.sub(r'\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', r'(\1)/(\2)', s_)
    return nsimplify(sp.sympify(s_))

D1 = []
def chk(no, val, wrongs):
    it = IT[no]; chv = [num(c_) for c_ in it['choices']]; ws = [num(w) for w in it['wrongs']]
    dd = {chv[i + 1] - chv[i] for i in range(4)}
    good = (it['ans'] == WANT[no] and nsimplify(val) == chv[it['ans'] - 1] and len(set(chv)) == 5 and len(dd) == 1 and 0 not in dd
            and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w != nsimplify(val) for w in ws)
            and chv == sorted(chv))
    print(f'{no}번: 계산 {val}, 선지 {chv[it["ans"] - 1]} (위치 {it["ans"]}), 공차 {chv[1] - chv[0]}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good
    if dd == {1}: D1.append(no)
    nums = {nsimplify(v) for v in re.findall(r'(?<![\w^{])\d+', it['body'])}   # 정답이 본문에 나온 수와 같지 않음
    full = it['body'] + ''.join(v for _, v in it.get('cond', []))
    nums = {nsimplify(v) for v in re.findall(r'(?<![\w^{])\d+', full)}
    assert abs(nsimplify(val)) not in nums, (no, val)

def nroots(poly):
    return sorted(set(sp.real_roots(Poly(poly, x))))

def nreal(poly):
    return len(nroots(poly))

# ===== 원문 풀이 =====
# J11: 점 (1,4)에서의 접선 y=4x, 넓이 1/12
fJ = -x**3 + 2*x**2 + 3*x
lJ = diff(fJ, x).subs(x, 1)*(x - 1) + fJ.subs(x, 1); assert expand(lJ - 4*x) == 0
assert sp.factor(fJ - lJ) == -x*(x - 1)**2 and integrate(lJ - fJ, (x, 0, 1)) == R(1, 12)
# I28: 우함수 x⁴+px²+q, f(0)=1, f'(1)=0 → f(2)=9
fI = x**4 + p*x**2 + q
sI = solve([fI.subs(x, 0) - 1, diff(fI, x).subs(x, 1)], [p, q], dict=True)[0]; assert fI.subs(sI).subs(x, 2) == 9
# M15: −1 ≤ m ≤ 15/8, 합 7/8
uM = sp.minimum(2*x**2 - 9*x + 12, x, sp.Interval.open(0, sp.oo)); assert uM == R(15, 8) and uM - 1 == R(7, 8)
# M10: a=h(x)=−x⁴+(4/3)x³+4x²−2, 세 실근 a=−1/3, −2 → 합 −7/3
hM = R(4, 3)*x**3 + 4*x**2 - 2 - x**4
three = [aa for aa in [hM.subs(x, c_) for c_ in nroots(diff(hM, x))] if nreal(hM - aa) == 3]
assert sorted(three) == [-2, R(-1, 3)] and sum(three) == R(-7, 3)

# ===== 5번 =====
f5 = -x**3 + 2*x**2 + 3*x
def area5(tt):
    l = diff(f5, x).subs(x, tt)*(x - tt) + f5.subs(x, tt)
    rr = nroots(expand(f5 - l))
    assert len(rr) == 2 and tt in rr                                     # 접점 + 나머지 교점 하나
    ss = [r_ for r_ in rr if r_ != tt][0]
    assert ss == 2 - 2*tt                                                # x² 계수 비교 s=2−2t
    return abs(integrate(f5 - l, (x, min(tt, ss), max(tt, ss))))
for j in range(-12, 13):
    tt = R(j, 4)
    if tt != R(2, 3): assert area5(tt) == (3*tt - 2)**4/12
# 넓이 108인 t 전수: (3t−2)⁴/12=108
ts = solve((3*t - 2)**4/12 - 108, t); ts = sorted(r_ for r_ in ts if r_.is_real)
assert ts == [R(-4, 3), R(8, 3)]
for tt in ts: assert area5(tt) == 108
pos5 = [tt for tt in ts if tt > 0]; assert len(pos5) == 1
ans5 = pos5[0]
w5 = [r_ for r_ in solve((3*t)**4/12 - 108, t) if r_.is_real and r_ > 0][0]; assert w5 == 2     # y=x³ 습관 s=−2t
chk(5, ans5, [w5])
print('ABLATION 5 t는 양수: 필요(빼면 t=-4/3도 넓이 108, 답이 둘)')
for A_ in (R(27, 4), R(4, 3)):
    tv = [r_ for r_ in solve((3*t - 2)**4/12 - A_, t) if r_.is_real and r_ > 0]
    print(f'ABLATION 5 넓이 108: 필요(넓이 {A_}이면 양수 t={tv})'); assert ans5 not in tv

# ===== 6번 =====
cs6 = symbols('c0:5'); f6 = x**4 + sum(cs6[i]*x**i for i in range(4))       # 최고차항 1인 사차 일반형
# (가): 모든 a에 대하여 ∫_0^{-a} f' = ∫_0^{a} f'  ⇔ 계수 비교
lhs = integrate(diff(f6, x), (x, 0, -a)) - integrate(diff(f6, x), (x, 0, a))
ev = solve(Poly(expand(lhs), a).all_coeffs(), cs6, dict=True); assert len(ev) == 1
f6e = f6.subs(ev[0]); assert expand(f6e.subs(x, -x) - f6e) == 0            # 우함수
L6 = sp.limit(integrate(diff(f6e, x).subs(x, t), (t, 1, 1 + h))/h, h, 0)
assert expand(L6 - diff(f6e, x).subs(x, 1)) == 0                        # 극한 = f'(1)
sol6 = solve([f6e.subs(x, 0) + 1, L6 + 2], [cs6[0], cs6[2]], dict=True); assert len(sol6) == 1
F6 = f6e.subs(sol6[0]); assert expand(F6 - (x**4 - 3*x**2 - 1)) == 0
ans6 = F6.subs(x, 2); assert ans6 == 3
assert F6.subs(x, 1) != 0 and diff(F6, x).subs(x, 1) != 0               # 원문의 f(1)=f'(1)=0 우연이 깨짐
sw = solve([f6e.subs(x, 0) + 1, f6e.subs(x, 1) + 2], [cs6[0], cs6[2]], dict=True)[0]
w6 = f6e.subs(sw).subs(x, 2); assert w6 == 7                            # 극한을 f(1)로 읽음
chk(6, ans6, [w6])
s6 = solve([f6.subs(x, 0) + 1, sp.limit(integrate(diff(f6, x).subs(x, t), (t, 1, 1 + h))/h, h, 0) + 2], [cs6[0], cs6[2]], dict=True)
print('ABLATION 6 (가): 필요(빼면 f(2)=', sp.expand(f6.subs(s6[0]).subs(x, 2)), '로 계수가 남음)'); assert f6.subs(s6[0]).subs(x, 2).free_symbols
for c0, L in ((-2, -2), (-1, 2)):
    sv = solve([f6e.subs(x, 0) - c0, L6 - L], [cs6[0], cs6[2]], dict=True)[0]; vv = f6e.subs(sv).subs(x, 2)
    print(f'ABLATION 6 (나): 필요(f(0)={c0}, 극한값 {L}이면 f(2)={vv})'); assert vv != 3

# ===== 7번 =====
c7 = 2*x**3 + a*x**2 + 12*x + 1
av = solve(diff(c7, x).subs(x, 2), a); assert av == [-9]
C7 = c7.subs(a, -9); assert diff(C7, x, 2).subs(x, 2) > 0                # x=2에서 극소
L7 = x**2 - 3*x + 1
def ok7(mm, Cr=C7, Ll=L7):
    """모든 실수 x에서 f ≥ mx+1 인가 (조각별 정확 판정)"""
    # x ≥ 0 쪽: Cr − (mx+1) ≥ 0 on [0, ∞)
    d1 = expand(Cr - mm*x - 1)
    cands = [R(0)] + [r_ for r_ in nroots(diff(d1, x)) if r_ > 0]
    if min(d1.subs(x, c_) for c_ in cands) < 0: return False
    # x < 0 쪽: Ll − (mx+1) ≥ 0 on (−∞, 0)
    d2 = expand(Ll - mm*x - 1)
    cands = [r_ for r_ in nroots(diff(d2, x)) if r_ < 0] + [R(-1, 10**6)]
    return min(d2.subs(x, c_) for c_ in cands) >= 0 and sp.limit(d2, x, -sp.oo) >= 0 and d2.subs(x, 0) >= 0
good7 = [mm for mm in range(-20, 21) if ok7(mm)]
assert good7 == [-3, -2, -1, 0, 1]
assert ok7(R(15, 8)) and not ok7(R(15, 8) + R(1, 1000)) and ok7(-3) and not ok7(R(-3) - R(1, 1000))   # 범위 끝 확인
ans7 = len(good7); assert ans7 == 5
w7a = len([mm for mm in good7 if mm > -3]); assert w7a == 4               # 끝점 −3 제외
slope = (C7.subs(x, 2) - 1)/2; assert slope == 2 and C7.subs(x, 2) == 5
w7b = len([mm for mm in range(-20, 21) if -3 <= mm <= slope]); assert w7b == 6   # 극소점 직선 기울기 2
chk(7, ans7, [w7a, w7b])
print('ABLATION 7 x=2에서 극소(a): 필요')
for aa in (-8, -10):
    gg = [mm for mm in range(-20, 21) if ok7(mm, c7.subs(a, aa))]
    print(f'  a={aa}이면 정수 m {len(gg)}개'); assert len(gg) != 5
g7o = [mm for mm in range(-20, 21) if ok7(mm, C7, 1 - x)]
print('ABLATION 7 왼쪽 조각 x²-3x+1: 필요(원문 1-x이면', len(g7o), '개)'); assert g7o == [-1, 0, 1]

# ===== 8번 =====
f8 = 3*x**4 + a; g8 = 8*x**3 + b*x**2 + 1
bv = solve(g8.subs(x, 1) - 27, b); assert bv == [18]
G8 = g8.subs(b, 18); H8 = expand(G8 - 3*x**4)
assert sp.factor(diff(H8, x)) == -12*x*(x - 3)*(x + 1)
assert [H8.subs(x, c_) for c_ in (-1, 0, 3)] == [8, 1, 136]
def cnt8(aa, G=G8):
    return nreal(expand(3*x**4 + aa - G))
four = [aa for aa in range(-50, 200) if cnt8(aa) == 4]
assert four == list(range(2, 8))
for aa in (1, 8): assert cnt8(aa) == 3
ans8 = len(four); assert ans8 == 6
w8a = len(range(2, 9)); w8b = len(range(1, 9)); assert (w8a, w8b) == (7, 8)
chk(8, ans8, [w8a, w8b])
for pt in ((1, 25), (1, 29)):
    bb = solve(g8.subs(x, pt[0]) - pt[1], b)[0]; Gb = g8.subs(b, bb)
    cc = len([aa for aa in range(-200, 400) if cnt8(aa, Gb) == 4])
    print(f'ABLATION 8 점 (1,27): 필요(점 {pt}이면 b={bb}, 정수 a {cc}개)'); assert cc != 6
c3 = len([aa for aa in range(-50, 200) if cnt8(aa) == 2])
print('ABLATION 8 네 실근: 필요(두 실근이면 정수 a', c3, '개 이상 — 아래로 무한)')

assert [IT[n]['ans'] for n in (5, 6, 7, 8)] == [5, 1, 3, 2]
print('공차 1 문항:', D1)
assert len(D1) >= 1, D1
print('ALL OK')
