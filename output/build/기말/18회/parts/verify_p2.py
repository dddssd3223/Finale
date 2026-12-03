# -*- coding: utf-8 -*-
# p2.py (18회 5·6·7·8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(일반형·전수) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, Poly
x, t, C, k, a, b = symbols('x t C k a b', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 2, 6: 4, 7: 3, 8: 3}                                      # 분담표 정답 목표 그대로
REF = {5: 'I12 후보_순위 3', 6: 'I3 학교식_예상 1', 7: 'M25 결합 1', 8: 'J24 후보_순위 3'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[n]['key'] for n in (5, 6, 7, 8)] == ['I12', 'I3', 'M25', 'J24']
for n, it in IT.items():
    assert it['db_ref'] == REF[n] and it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐')
    assert it['ops'] and all(o in OPS for o in it['ops'])
    if n in (5, 6, 7): assert COEF & set(it['ops']), n               # 계수 ● 자리
    assert '함정 추가' not in it['vtype'] and it['level'] == '중'
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src', 'body', 'precedent'):
        assert it[f]
    assert 'class="fig"' not in it['body'] and 'bogi' not in it and 'cond' not in it   # 그림·보기형·상자 없음(원문대로)
    full = it['body']
    assert '<br' not in full and '<div' not in full and '\n' not in full   # 들여쓴 줄·강제 줄바꿈 금지
    for w in it['wrongs']:
        ww = w.replace(r'\frac', r'\dfrac')
        assert f'{CIRC[it["choices"].index(w)]} \\({ww}\\)' in it['wrong'], (n, w)
    for bad in ('log', '이러한', '이와 같은', '역함수', '합은?', '중근', '접한다', '마다', '속한'):
        assert bad not in full, (n, bad)
    for mm in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', full, re.S):
        assert '<' not in ''.join(mm) and '>' not in ''.join(mm), (n, mm)
# 같은 쪽(5–8) 넓이는 하나(8번), 수직선 운동 없음
assert [n for n in IT if '넓이' in IT[n]['body']] == [8] and not any('수직선' in IT[n]['body'] or '속도' in IT[n]['body'] for n in IT)
assert '접선' not in IT[8]['body'] and '넓이' not in IT[7]['body']        # 이웃 7·8 소재 다름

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
    assert abs(nsimplify(val)) not in nums, (no, val)

def nroots(poly):
    return sorted(set(sp.real_roots(Poly(poly, x))))

def ext(fx, lo, hi):
    cs = [lo, hi] + [r for r in nroots(diff(fx, x)) if lo <= r <= hi]
    vs = [fx.subs(x, c_) for c_ in cs]
    return max(vs), min(vs)

# ===== 원문 풀이 =====
# I12: f=∫0^x(3t²+a)dt, lim_{x→1}(f−3)/(x²−1)=b → a+10b=27
fI = integrate(3*t**2 + a, (t, 0, x)); aI = solve(fI.subs(x, 1) - 3, a)[0]
bI = sp.limit((fI.subs(a, aI) - 3)/(x**2 - 1), x, 1); assert aI + 10*bI == 27
# I3: F=f+2x³−7x² → f=6x²−2x−2, f=5x²의 근의 합 2
cs3 = symbols('q0:4'); f3 = sum(cs3[i]*x**i for i in range(4))
s3 = solve(Poly(expand(f3 - diff(f3, x) - 6*x**2 + 14*x), x).all_coeffs(), cs3, dict=True)
assert len(s3) == 1; fo = f3.subs(s3[0]); assert expand(fo - (6*x**2 - 2*x - 2)) == 0
r3 = nroots(fo - 5*x**2); assert len(r3) == 2 and sum(r3) == 2
# M25: f=−x³+6x², p=4, g=f(t)−tf'(t), [−2,2] 최솟값 −40
fM = -x**3 + 6*x**2; gM = fM - x*diff(fM, x); assert ext(gM, -2, 2)[1] == -40
# J24: f−x=x(x−2)², S1=8/3, S2=19/3 → 9 (원문 답)
fJ = x**3 - 4*x**2 + 5*x; assert sp.factor(fJ - x) == x*(x - 2)**2
S1 = 2*integrate(fJ - x, (x, 0, 2)); S2 = 2*(integrate(fJ - x, (x, 2, 3)) + integrate(9 - 2*x, (x, 3, R(9, 2))))
assert S1 + S2 == 9

# ===== 5번 =====
f5 = integrate(3*x**2 - 3, x) + C
# 극한이 존재 ⇔ f(k)=0 (아니면 발산), 그때 값은 f'(k). (k, C) 전수
sols5 = solve([f5.subs(x, k), diff(f5, x).subs(x, k) - 9], [k, C], dict=True)
assert sorted((s_[k], s_[C]) for s_ in sols5) == [(-2, 2), (2, -2)]
pos = [s_ for s_ in sols5 if s_[k] > 0]; assert len(pos) == 1
F5 = f5.subs(C, pos[0][C]); kk = pos[0][k]
assert sp.limit(F5/(x - kk), x, kk) == 9                               # 극한 직접 확인
for cc in (0, 1, -1, 5):                                               # f(k)≠0이면 극한 없음
    if F5.subs(C, 0).subs(x, kk) + cc != 0:
        assert sp.limit((F5 + cc)/(x - kk), x, kk, '+') != sp.limit((F5 + cc)/(x - kk), x, kk, '-') or abs(sp.limit((F5 + cc)/(x - kk), x, kk, '+')) == sp.oo
ans5 = F5.subs(x, 1); assert ans5 == -4
w5 = f5.subs(C, 0).subs(x, 1); assert w5 == -2                         # 적분상수 0 습관
chk(5, ans5, [w5])
neg = [s_ for s_ in sols5 if s_[k] < 0][0]
print('ABLATION 5 k는 양수: 필요(빼면 k=-2, f(1)=', f5.subs(C, neg[C]).subs(x, 1), '도 되어 답이 둘)'); assert f5.subs(C, neg[C]).subs(x, 1) != -4
s5b = solve([f5.subs(x, k), diff(f5, x).subs(x, k) - 12], [k, C], dict=True)
v5b = [f5.subs(C, s_[C]).subs(x, 1) for s_ in s5b if s_[k] > 0]
print('ABLATION 5 극한값 9: 필요(12이면 f(1)=', v5b, ')'); assert v5b != [-4]
print('ABLATION 5 극한 조건 전체: 필요(빼면 적분상수가 남음)')

# ===== 6번 =====
cs6 = symbols('c0:6'); f6 = sum(cs6[i]*x**i for i in range(6))           # 5차 이하 일반형 전수
P6 = -2*x**3 + 2*x**2 + 2*x
F6 = (x - 1)*f6 + P6
eq6 = Poly(expand(diff(F6, x) - f6), x).all_coeffs()                    # F'=f
s6 = solve(eq6, cs6, dict=True); assert len(s6) == 1
f6g = expand(f6.subs(s6[0])); free6 = f6g.free_symbols - {x}; assert len(free6) == 1   # 상수 하나가 남음
c6 = free6.pop(); assert expand(f6g - c6 - (3*x**2 + 2*x)) == 0
cv = solve(F6.subs(s6[0]).subs(x, 0) - 1, c6); assert cv == [-1]
f6 = f6g.subs(c6, -1); assert expand(f6 - (3*x**2 + 2*x - 1)) == 0
def one_root_ks(fx):
    """방정식 fx=kx²의 서로 다른 실근이 1개인 k (전수: 이차항 0 / 판별식 0 / 그 밖의 k 표본 확인)"""
    out = []
    for kk_ in set(solve(sp.Poly(fx - k*x**2, x).coeff_monomial(x**2), k)) | set(solve(sp.discriminant(fx - k*x**2, x), k)):
        if len(nroots(fx - kk_*x**2)) == 1: out.append(kk_)
    for kk_ in [R(j, 4) for j in range(-40, 41)]:
        if kk_ not in out: assert len(nroots(fx - kk_*x**2)) != 1 or kk_ in out
    return sorted(out)
K6 = one_root_ks(f6); assert K6 == [3, 4]
ans6 = max(K6)
w6a = max(solve(sp.discriminant(3*x**2 + 2*x + 1 - k*x**2, x), k)); assert w6a == 2   # (x−1) 빠뜨려 f(0)=1, 판별식만
w6b = 3                                                                  # 이차항 소거 k만
chk(6, ans6, [w6a, w6b])
for F0 in (0, 2):
    fv = f6g.subs(c6, -F0); print(f'ABLATION 6 F(0)=1: 필요(F(0)={F0}이면 k 최댓값 {max(one_root_ks(fv)) if one_root_ks(fv) else None})')
    assert (max(one_root_ks(fv)) if one_root_ks(fv) else None) != 4
print('ABLATION 6 항등식의 (x-1): 일함(빼면 원문 꼴 F=f+P가 되어 f를 계수 연쇄로 구함, 상수가 따로 정해짐)')

# ===== 7번 =====
f7 = -x**3 + b*x**2 + 9*x
bv = solve(diff(f7, x).subs(x, 3), b); assert bv == [3]
F7 = f7.subs(b, 3); assert diff(F7, x, 2).subs(x, 3) < 0                 # x=3에서 극대
def Qx(tt):
    """접점 tt에서의 접선과 곡선의 다른 교점 x좌표(직접 인수분해)"""
    l = diff(F7, x).subs(x, tt)*(x - tt) + F7.subs(x, tt)
    rs = [r for r in nroots(sp.expand(F7 - l)) if r != tt]
    return rs[0] if len(rs) == 1 else None
for j in range(-10, 6):                                                  # t∈[−1,1/2] 표본: Q가 하나, s=3−2t
    tt = R(j, 10); assert Qx(tt) == 3 - 2*tt
assert Qx(1) is None                                                     # 변곡점 t=1은 구간 밖
h7 = F7.subs(x, 3 - 2*t)
Mx, mn = ext(h7.subs(t, x), -1, R(1, 2)); ans7 = Mx; assert ans7 == 27
w7 = max(h7.subs(t, -1), h7.subs(t, R(1, 2))); assert w7 == 22          # 끝값만 비교
chk(7, ans7, [w7])
print('ABLATION 7 x=3에서 극대(b): 필요(빼면 b 미정, Q의 위치 s=b-2t가 정해지지 않음)')
for bb in (2, 4):
    Fb = f7.subs(b, bb); hb = Fb.subs(x, bb - 2*t); vb = ext(hb.subs(t, x), -1, R(1, 2))[0]
    print(f'  b={bb}이면 최댓값 {sp.N(vb, 6)}'); assert vb != 27
v_r = ext(h7.subs(t, x), R(3, 2), 2)[0]
print('ABLATION 7 구간 [-1, 1/2]: 필요(t∈[3/2,2]이면 최댓값', v_r, ')'); assert v_r != 27
print('ABLATION 7 Q(다시 만나는 점) 대신 y절편(원문): 최댓값', ext((F7 - x*diff(F7, x)), -1, R(1, 2))[0])

# ===== 8번 =====
f8 = 3*x**3 - 12*x**2 + a*x
av = solve(f8.subs(x, 2) - 2, a); assert av == [13]
F8 = f8.subs(a, 13); g8 = 2*x - F8
assert sp.factor(F8 - x) == 3*x*(x - 2)**2                              # 원문 x(x-2)² 구조
d8 = sp.factor(F8 - g8); assert d8 == 6*x*(x - 2)**2
assert nroots(F8 - g8) == [0, 2] and all((F8 - g8).subs(x, R(j, 10)) >= 0 for j in range(0, 21))
ans8 = integrate(F8 - g8, (x, 0, 2)); assert ans8 == 8
w8 = integrate(F8 - x, (x, 0, 2)); assert w8 == 4                 # 2배 누락
chk(8, ans8, [w8])
for pt in ((2, 4), (2, 0)):
    av2 = solve(f8.subs(x, pt[0]) - pt[1], a)[0]; dd = sp.expand(2*f8.subs(a, av2) - 2*x); rr = nroots(dd)
    A2 = sum(abs(integrate(dd, (x, rr[i], rr[i + 1]))) for i in range(len(rr) - 1))
    print(f'ABLATION 8 점 (2,2): 필요(점 {pt}이면 a={av2}, 넓이 {sp.N(A2, 6)})'); assert A2 != 8
print('ABLATION 8 g=2x-f: 필요(g 대신 y=x이면', w8, ')')

assert [IT[n]['ans'] for n in (5, 6, 7, 8)] == [2, 4, 3, 3]
print('공차 1 문항:', D1)
assert len(D1) >= 2, D1
print('ALL OK')
