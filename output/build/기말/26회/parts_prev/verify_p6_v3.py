# -*- coding: utf-8 -*-
# A18 3판 (26회 18번, 원문 D40, db_ref 'D40 후보_순위 2') 검증
# 원문 풀이 · 정답 유일(갈래 짝 전수 + (a, b) 격자) · 선지 등차 · 오답 경로 값
# · 조건마다 따로 적용한 후보표 · 우회로 여섯 · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x, a, b, d = sp.symbols('x a b d', real=True)
R = sp.Rational
SRC = open(os.path.join(HERE, 'p6_v3.py'), encoding='utf-8').read()
ns = {}; exec(SRC, ns)
it = ns['ITEMS'][18]

# ---------- 형식 · 메타 ----------
assert it['cand'] == 'A18' and it['key'] == 'D40' and it['db_ref'] == 'D40 후보_순위 2' and it['level'] == '최상'
assert it['bunseok'] is False and set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}   # 분담표: 계수 ●
assert 'core' not in it and not it.get('cond') and len(it['wrongs']) >= 2
full = it['body']
for w_ in ('오직', '<img', '<br', '<div', 'style', '값의 합', '모든', '이러한', '중근', r'\sum', '넓이', '최댓값', '최솟값', '증가', '감소', '보기', '다음 조건'):
    assert w_ not in full, w_
for m_ in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', full, re.S):
    assert '<' not in m_ and '>' not in m_, m_
assert full.rstrip().endswith(r'\(f(1)\)의 값은?')
assert '원점을 지나고' in full and r'\(f(x)=-15x\), \(f(x)=-24x\)의 서로 다른 실근의 개수는 각각 \(2\)' in full
assert r'극댓값이 \(8\)' in full
assert '\\(f(0)=0\\)인' not in full   # 16번 수식어와 다르게
for s_ in ('a', 'b', 'k', 'm', 'p', 'q', 't'):   # 척도 문자 · 미정계수를 본문에 두지 않음
    assert not re.search(r'\\\(\s*' + s_ + r'\s*\\\)', full), s_
head = ''.join(l for l in SRC.splitlines(True)[:5] if l.startswith('#'))
assert not re.search(r'a\s*=|-20|-15|-6|극대|갈래 \(|중근', head) and '풀이' in head
print('형식 · 메타 OK')

# ---------- 도구 ----------
def rroots(e):
    return sorted(set(sp.real_roots(sp.Poly(sp.expand(e), x))), key=float)
def cnt(fx, m): return len(rroots(fx - m*x))
def extrema(fx):
    """(극댓값 목록, 극솟값 목록)"""
    fp = sp.diff(fx, x); mx, mn = [], []
    for r in rroots(fp):
        k = 1
        while sp.diff(fx, x, k + 1).subs(x, r) == 0: k += 1
        if k % 2 == 0: continue
        (mn if sp.diff(fx, x, k + 1).subs(x, r) > 0 else mx).append(sp.nsimplify(fx.subs(x, r)))
    return mx, mn
M1, M2, V = -15, -24, 8

# ---------- 원문 D40 ----------
fo = x**3 + a*x**2 + b*x
bo = sp.solve(sp.diff(fo, x).subs(x, 3), b)[0]
go = sp.expand(fo.subs(b, bo) - 9*x)
co = sp.Poly(sp.cancel(go / x), x).all_coeffs()
cand_o = set(sp.solve(co[1]**2 - 4*co[0]*co[2], a)) | set(sp.solve(co[2], a))
ok_o = []
for av in cand_o:
    fv = sp.expand(fo.subs(b, bo).subs(a, av))
    fpv = sp.diff(fv, x)
    if cnt(fv, 9) == 2 and sp.diff(fpv, x).subs(x, 3) < 0: ok_o.append(fv)
assert len(ok_o) == 1 and sp.expand(ok_o[0] - (x**3 - 12*x**2 + 45*x)) == 0
assert extrema(ok_o[0])[1] == [50] and str(F.I['D40'][2]) == '50'
print('원문 D40: f=x^3-12x^2+45x, 극솟값 50 OK')

# ---------- 변형: 갈래 짝 전수 ----------
fg = x**3 + a*x**2 + b*x + d
assert sp.solve(fg.subs(x, 0), d) == [0]          # 원점을 지남
f0 = x**3 + a*x**2 + b*x
for m in (M1, M2):
    assert sp.expand(f0 - m*x - x*(x**2 + a*x + b - m)) == 0
# 이차식 x^2+ax+(b-m)에 대하여 '실근 2개' ⇔ T: a^2=4(b-m), a≠0  또는  Z: b=m, a≠0
# (근거: 0이 중근이면 a=0, b=m → x^3 하나 · 실근 없음/서로 다른 0 아닌 두 근이면 1개/3개)
def eqs(kind, m): return a**2 - 4*(b - m) if kind == 'T' else b - m
pairs = {}
for k1 in 'TZ':
    for k2 in 'TZ':
        s = [t for t in sp.solve([eqs(k1, M1), eqs(k2, M2)], [a, b], dict=True) if t[a] != 0]
        pairs[k1 + k2] = s
assert pairs['TT'] == [] and pairs['ZZ'] == [] and pairs['TZ'] == []
assert sorted([(t[a], t[b]) for t in pairs['ZT']]) == [(-6, -15), (6, -15)]
# TZ: b=-24, a^2=4(-24+15)=-36 → 실수해 없음
assert sp.solve([eqs('T', M1), eqs('Z', M2)], [a, b], dict=True) == [] or all(not t[a].is_real for t in sp.solve([a**2 - 4*(b - M1), b - M2], [a, b], dict=True))
CAND = [(-6, -15), (6, -15)]
for av, bv in CAND:
    fv = x**3 + av*x**2 + bv*x
    assert cnt(fv, M1) == 2 and cnt(fv, M2) == 2
fA = x**3 - 6*x**2 - 15*x; fB = x**3 + 6*x**2 - 15*x
same = lambda u, v: sp.expand(u - v) == 0
assert same(fA + 15*x, x**2*(x - 6)) and same(fA + 24*x, x*(x - 3)**2)
assert same(sp.diff(fA, x), 3*(x - 5)*(x + 1)) and same(sp.diff(fB, x), 3*(x - 1)*(x + 5))
assert extrema(fA) == ([8], [-100]) and extrema(fB) == ([100], [-8])
ANS = fA.subs(x, 1); assert ANS == -20
# (a, b) 격자 전수 (갈래 분석을 쓰지 않고 세 조건을 직접 확인)
hits = set()
for av in [R(i, 2) for i in range(-40, 41)]:
    for bv in range(-60, 61):
        fv = x**3 + av*x**2 + bv*x
        if cnt(fv, M1) == 2 and cnt(fv, M2) == 2:
            hits.add((av, bv))
assert hits == {(-6, -15), (6, -15)}, hits
assert [h for h in hits if V in extrema(x**3 + h[0]*x**2 + h[1]*x)[0]] == [(-6, -15)]
print('정답: f=x^3-6x^2-15x, f(1) (유일: 갈래 짝 전수 + (a, b) 격자) OK')

# ---------- 선지 ----------
ch = [sp.Rational(c) for c in it['choices']]
assert len(set(ch)) == 5 and {ch[i + 1] - ch[i] for i in range(4)} == {3}
assert ch[it['ans'] - 1] == ANS and it['ans'] == 1
for w_ in it['wrongs']: assert w_ in it['choices'] and sp.Rational(w_) != ANS
bnums = {int(s) for s in re.findall(r'(?<![\d.])-?\d+', full)}
assert ANS not in bnums and ANS != 50
assert [1 + av - 15 for av in (-6, -3, 0, 3, 6)] == ch
print('선지 -20, -17, -14, -11, -8 (오름차순, 공차 3), 정답 ① OK')

# ---------- 오답 경로 값 ----------
W = {}
W['a^2=36에서 a=6 (극댓값 확인 생략)'] = fB.subs(x, 1)
W['판별식 4 누락 a^2=9, a=-3'] = (x**3 - 3*x**2 - 15*x).subs(x, 1)
W['판별식 4 누락 a^2=9, a=3'] = (x**3 + 3*x**2 - 15*x).subs(x, 1)
W['a=0 짐작 (x^3-15x)'] = (x**3 - 15*x).subs(x, 1)
assert list(W.values()) == [-8, -17, -11, -14]
assert extrema(fB)[0] == [100] and extrema(fB)[1] == [-8]      # ⑤는 a=6 함수의 극솟값
assert cnt(x**3 - 15*x, M1) == 1                                   # a=0이면 (나) 불성립
for av in (-3, 3):   # a=±3은 두 방정식 조건을 어김
    fv = x**3 + av*x**2 - 15*x
    assert cnt(fv, M2) != 2
assert [ch.index(v) + 1 for v in W.values()] == [5, 2, 4, 3]
for k_, v_ in W.items(): print('  오답 경로', k_, '→', v_)
print('오답 경로 OK')

# ---------- 조건마다 따로 적용한 후보표 ----------
def single_line_max(m, val=V):
    """f(0)=0, 방정식 f(x)=mx의 실근 2, 극댓값 val 인 실수 a의 근사값 목록 (T: b=a^2/4+m, Z: b=m)"""
    out = []
    for kind in 'TZ':
        bexpr = a**2/4 + m if kind == 'T' else sp.Integer(m)
        fx = x**3 + a*x**2 + bexpr*x
        xm = (-2*a - sp.sqrt(4*a**2 - 12*bexpr))/6            # 극대인 점(작은 임계점)
        g = sp.lambdify(a, fx.subs(x, xm) - val, 'mpmath')
        import mpmath as mp
        grid = [i/20 for i in range(-1200, 1201)]
        vals = []
        for gv in grid:
            try:
                v_ = g(gv); vals.append(float(mp.re(v_)) if abs(mp.im(v_)) < 1e-12 and 4*gv*gv - 12*float(bexpr.subs(a, gv)) > 0 else None)
            except Exception: vals.append(None)
        for i in range(1, len(grid)):
            if vals[i] is None or vals[i - 1] is None or gv == 0: continue
            if vals[i - 1] * vals[i] <= 0:
                r_ = mp.findroot(g, (grid[i - 1] + grid[i])/2)
                r_ = round(float(mp.re(r_)), 3)
                if r_ != 0 and r_ not in out: out.append(r_)
    return sorted(out)
s1 = single_line_max(M1); s2 = single_line_max(M2)
assert len(s1) == 3 and -6.0 in s1 and len(s2) == 3 and -6.0 in s2, (s1, s2)
assert set(s1) & set(s2) == {-6.0}
print(f'후보표: 두 방정식 → (a,b)=(±6,-15), f(1)∈{{-20,-8}} · 극댓값8+f=-15x만 → a≈{s1} · 극댓값8+f=-24x만 → a≈{s2} · 셋 → a=-6 OK')
print('  버리는 판단: 같은 갈래 짝 → 두 방정식 모순 / b=-24 배치 → a^2<0 / a=6 → 극댓값 100 — 서로 다른 판단')

# ---------- 우회로 여섯 ----------
assert (x**3 - 15*x).subs(x, 1) in ch and (x**3 - 15*x).subs(x, 1) != ANS
print('BYPASS ① 정수 짐작: 가장 간단한 x^3-15x → -14 오답(실근 하나) — 막힘')
print('BYPASS ② 범위 논법: 부등식 조건 없음 — 해당 없음(막힘)')
print('BYPASS ③ 구간 끝 일치: 구간 · 경계값 없음 — 해당 없음(막힘)')
assert {fA.subs(x, 1), fB.subs(x, 1)} <= set(ch)
print('BYPASS ④ 선지 소거: 두 방정식만으로 남는 -20, -8 모두 선지 안 — 막힘')
# 선지 역대입: f(1)=v 는 a+b=v-1 하나 → (a, b)가 하나로 정해지지 않음
for v in ch:
    fam = [(av, v - 1 - av) for av in range(-20, 21)]
    ok = [(p, q) for p, q in fam if cnt(x**3 + p*x**2 + q*x, M1) == 2 and cnt(x**3 + p*x**2 + q*x, M2) == 2]
    assert ok == ([(-6, -15)] if v == -20 else [(6, -15)] if v == -8 else []), (v, ok)
print('BYPASS ⑤ 선지 역대입: f(1)=v 하나로는 a+b만 정해져 두 방정식 조건을 다시 풀어야 함(정공과 같은 판단) — 막힘')
assert pairs['TT'] == [] and extrema(fB)[0] != [V] and fB.subs(x, 1) != ANS
print('BYPASS ⑥ 첫 갈래: 두 방정식을 모두 중근 갈래로 보면 모순, a^2=36에서 먼저 잡는 a=6은 오답 ⑤ — 막힘')

# ---------- 조건 빼 보기 ----------
abl = {}
abl['극댓값 8 삭제'] = {fA.subs(x, 1), fB.subs(x, 1)}
abl['f(x)=-24x 삭제 (a 값)'] = set(s1)
abl['f(x)=-15x 삭제 (a 값)'] = set(s2)
def drop_origin():
    """원점 조건을 빼고 상수항 d를 둔다: 두 3차식의 판별식 0, 극댓값 8 (수치 해, 결정적 시작점)"""
    xm = sp.Symbol('xm')
    g1 = x**3 + a*x**2 + (b + 15)*x + d
    E = [sp.discriminant(g1, x), sp.discriminant(g1 + 9*x, x), 3*xm**2 + 2*a*xm + b, xm**3 + a*xm**2 + b*xm + d - V]
    out = set()
    for st in [(-10, -19, -0.5, -1), (-6.1, -15.1, 0.01, -1.01)]:
        A_, B_, D_, X_ = [sp.Float(v, 30) for v in sp.nsolve(E, [a, b, d, xm], st, prec=30)]
        h_ = x**3 + A_*x**2 + B_*x + D_
        assert 6*X_ + 2*A_ < 0                                     # 극대인 점
        for m in (M1, M2):                                          # 실근 2개(수치)
            gm = sp.expand(h_ - m*x)
            cr = [r for r in sp.Poly(sp.diff(gm, x), x).nroots(n=30) if abs(sp.im(r)) < 1e-20]
            dbl = [r for r in cr if abs(gm.subs(x, r)) < 1e-15 and abs(sp.diff(gm, x, 2).subs(x, r)) > 1e-6]
            rr = dbl   # 판별식 0인 삼차식: 실수 중근 하나 + 단순근 하나 = 서로 다른 실근 2개(삼중근 아님)
            assert len(rr) == 1, rr
        out.add(round(float(h_.subs(x, 1)), 4))
    return out
abl['원점 삭제(상수항 d 허용)'] = drop_origin()
for k_, v_ in abl.items():
    tag = '군더더기(답 그대로)' if v_ == {ANS} else f'필요({"값 " + str(sorted(v_)) if len(v_) <= 4 else str(len(v_)) + "개 값"})'
    print(f'ABLATION 18 {k_}: {tag}')
    assert v_ != {ANS}
assert abl['극댓값 8 삭제'] == {-20, -8}
assert len(abl['원점 삭제(상수항 d 허용)']) == 2 and -20.0 in abl['원점 삭제(상수항 d 허용)']
print('조건 빼 보기 OK')

# ---------- sol 대조 ----------
S = it['sol']
for tok in ('x^2+ax+b-m', 'a^2=4(b-m)', '4(b+15)=4(b+24)', '-36', 'b=-15', 'a^2=4(-15+24)=36', '3(x+5)(x-1)', '100', '3(x+1)(x-5)', '=8', 'x^3-6x^2-15x', '-20', 'x^2(x-6)', 'x(x-3)^2'):
    assert tok in S, tok
assert 'f\'\'' not in S
print('sol 대조 OK')

print('ALL OK')
