# -*- coding: utf-8 -*-
# A18 (15회 18번 후보, 원문 I43, db_ref 'I43 킬러 설계A') 검증
# 원문 풀이 · 구간 안·밖의 g 식 · 개형 갈래 전수(식 + 수치 훑기) · 정답 유일 · 선지 등차 · 오답 경로 재현
# · 조건 빼 보기 · 원문 원리 줄 시험 · 문장 길이 · 원문·N제 골격
import os, re, sys, html
import sympy as sp
from sympy import Rational as R
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/template/db/parts')
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
sys.path.insert(0, os.path.join(HERE, '..', '..', '지침'))
import items_final as F
x, t = sp.symbols('x t', real=True)
a = sp.symbols('a', positive=True)
p, q = sp.symbols('p q', real=True)
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'I43' and it['ans'] == 1 and it['db_ref'] == 'I43 킬러 설계A'
assert it['core']['axis'] == '①' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['level'] == '최상' and it['effect'] == '어려워짐' and it['bunseok'] is False and '함정 추가' not in it['vtype']
assert set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}      # 분담표: 계수 ●
assert 'cond' not in it and 'bogi' not in it                           # 분담표: 상자 원문대로(원문에 상자 없음)
full = it['body']
for s_ in (r"양수 \(a\)", r"\(f(-1)=f(1)=0\)인 이차함수 \(f(x)\)", r"g(x)=\int_{-a}^{a}|x-t|f(t)\,dt",
           r"\(g(a)=108\)", r"최솟값이 \(90\)", r"\(g'(1)\)의 값은?"):
    assert s_ in full, s_
for w_ in ('오직', '이러한', '이와 같은', '최댓값', '<img', '<br', '<div', '가능한 모든', '합은', '넓이', '접선', '수직선', '개수', '정수', '집합 \\('):
    assert w_ not in full, w_
assert not any(ln.startswith((' ', '\t')) for ln in full.split('\n'))   # 들여쓴 줄 없음
for kk in ('sol', 'fast', 'wrong', 'note', 'var', 'body'):
    assert not re.search(r'\\\([^)]*?[<>]', it[kk]), kk
for kk in ('setting', 'principle', 'new'):
    assert not re.search(r'\\\([^)]*?[<>]', it['core'][kk]), kk
# core·머리 주석에 정답·풀이 요지가 없는지(정해지는 a·계수·갈래를 나누는 수·정답)
head = open(os.path.join(HERE, 'p6.py')).read().split('ITEMS = {')[0]
for bad in ('a=3', 'p=3', r'\sqrt3', 'sqrt', '3x^2', '-4', r'\(9\)', 'a^2=9', '=12', '두 갈래', '갈래 (', 'x=0에서 최', '162'):
    assert bad not in it['core']['new'] and bad not in head, bad
CH = [sp.Integer(v) for v in it['choices']]
GA, MN = 108, 90                                                        # 본문 수치: g(a)=108, 최솟값 90

# ---------- 원문 I43 ----------
po, qo = sp.symbols('po qo', real=True)
fo = po*t**2 + qo
c0 = sp.integrate(sp.Abs(t)*fo, (t, -1, 1))                             # x=0 대입
gm2 = sp.integrate((t + 2)*fo, (t, -1, 1)) / (-2)                       # x=-2: |x-t|=t-x
so = sp.solve([c0, gm2 - 2], [po, qo], dict=True)
assert so == [{po: 6, qo: -3}] and fo.subs(so[0]).subs(t, 2) == 21 and F.I['I43'][2] == '21'
print('원문 I43: f(x)=6x^2-3, f(2)=21 OK')

# ---------- 변형: g(x)=∫_{-a}^{a}|x-t|f(t)dt, f(x)=p(x^2-1) ----------
f = p*(t**2 - 1)
g_in = sp.expand(sp.integrate((x - t)*f, (t, -a, x)) + sp.integrate((t - x)*f, (t, x, a)))     # -a<=x<=a
g_rt = sp.expand(sp.integrate((x - t)*f, (t, -a, a)))                                           # x>=a
g_lt = sp.expand(sp.integrate((t - x)*f, (t, -a, a)))                                           # x<=-a
B = sp.Rational(2, 3)*p*a*(a**2 - 3)
assert sp.expand(g_rt - B*x) == 0 and sp.expand(g_lt + B*x) == 0
assert sp.expand(sp.diff(g_in, x) - sp.Rational(2, 3)*p*x*(x**2 - 3)) == 0
assert sp.expand(sp.diff(g_in, x) - 2*sp.integrate(f, (t, 0, x))) == 0
assert sp.expand(g_in.subs(x, a) - g_rt.subs(x, a)) == 0 and sp.expand(g_in.subs(x, -a) - g_lt.subs(x, -a)) == 0   # 이어짐
assert sp.expand(sp.diff(g_in, x).subs(x, a) - B) == 0                                         # x=a에서 미분가능(기울기 이어짐)
assert sp.expand(g_in - g_in.subs(x, -x)) == 0                                                  # 구간 안에서 y축 대칭
E1 = sp.expand(g_rt.subs(x, a) - sp.Rational(2, 3)*p*a**2*(a**2 - 3)); assert E1 == 0           # g(a)
assert sp.expand((g_in.subs(x, a) - g_in.subs(x, sp.sqrt(3))) - p*(a**2 - 3)**2/6) == 0         # g(a)-g(√3)
assert sp.expand((g_in.subs(x, a) - g_in.subs(x, 0)) - p*a**2*(a**2 - 6)/6) == 0                # g(a)-g(0)
print("구간 밖 g(x)=±(2pa(a^2-3)/3)x, 구간 안 g'(x)=(2p/3)x(x^2-3), g(a)-g(√3)=p(a^2-3)^2/6, g(a)-g(0)=pa^2(a^2-6)/6 OK")

y = sp.symbols('y', positive=True)                                      # y=a^2
# (i) p>0, a>√3: 최소 g(±√3)
s1 = sp.solve([p*y*(y - 3) - R(3, 2)*GA, GA - p*(y - 3)**2/6 - MN], [p, y], dict=True)
s1 = [s for s in s1 if s[y] > 0]
assert s1 == [{p: 3, y: 9}] and s1[0][p] > 0 and s1[0][y] > 3
# (ii) p<0, a<√3: 최소 g(0)
s2 = sp.solve([p*y*(y - 3) - R(3, 2)*GA, GA - p*y*(y - 6)/6 - MN], [p, y], dict=True)
s2 = [s for s in s2 if s[y] > 0]
assert s2 == [{p: R(3, 2), y: 12}] and not (s2[0][p] < 0 and s2[0][y] < 3)
print('갈래 (i) p>0, a>√3: a^2=9, p=3 (맞음) / 갈래 (ii) p<0, a<√3: a^2=12, p=3/2 (범위에 맞지 않음) OK')
P0, A0 = 3, 3

# 수치로 전수 확인: g(a)=108을 만족시키는 (p, a)마다 실제 최솟값을 구해 90이 되는 a 찾기
import math
def gval(pv, av, xv):
    if abs(xv) >= av: return 2*pv*av*(av*av - 3)/3*abs(xv)
    return pv/6*xv**4 - pv*xv**2 + pv/2*av*av*(av*av - 2)
assert sp.expand(g_in - (p/6*x**4 - p*x**2 + p/2*a**2*(a**2 - 2))) == 0
def true_min(pv, av):
    slope = 2*pv*av*(av*av - 3)/3
    if slope < -1e-12: return None                                     # 구간 밖에서 한없이 작아짐
    cand = [0.0, av] + ([math.sqrt(3)] if av > math.sqrt(3) else [])
    m = min(gval(pv, av, c) for c in cand)
    xs = [i*av*3/3000 for i in range(3001)]
    assert min(gval(pv, av, c) for c in xs) >= m - 1e-6*max(1, abs(m))
    return m
hits = []; prev = None
N = 20000
for i in range(1, N + 1):
    av = i*12.0/N
    d = av*av*(av*av - 3)
    if abs(d) < 1e-9: prev = None; continue
    pv = 1.5*GA/d                                                       # g(a)=108
    m = true_min(pv, av)
    cur = None if m is None else m - MN
    if cur is not None and abs(cur) < 1e-7: hits.append(av)
    elif prev is not None and cur is not None and prev[1]*cur < 0 and abs(prev[1] - cur) < 50: hits.append((prev[0] + av)/2)
    prev = None if cur is None else (av, cur)
assert len(hits) == 1 and abs(hits[0] - 3) < 1e-3, hits
# 갈래 (ii)의 범위(0<a<√3)에서 실제 최솟값 g(0)=108-p a^2(a^2-6)/6은 90이 되지 않음(식)
m2 = sp.simplify(GA - (R(3, 2)*GA/(y*(y - 3)))*y*(y - 6)/6)
assert sp.solve(sp.Eq(m2, MN), y) == [12]
print('g(a)=108인 (p, a)를 0<a<=12에서 훑어 최솟값이 90인 경우는 a=3 하나(수치) OK')

gp = sp.Rational(2, 3)*p*x*(x**2 - 3)
ans = gp.subs({p: P0, x: 1})
assert 1 < A0 and ans == 2*sp.integrate(3*t**2 - 3, (t, 0, 1)) == -4 and CH[it['ans'] - 1] == ans
fin = g_in.subs({p: P0, a: A0})
assert sp.expand(fin - (x**4/2 - 3*x**2 + R(189, 2))) == 0 and fin.subs(x, sp.sqrt(3)) == MN and fin.subs(x, 3) == GA
print(f"a={A0}, f(x)=3x^2-3: 구간 안 g(x)=x^4/2-3x^2+189/2, g(3)=108, g(±√3)=90, g'(1)={ans} OK")

# ---------- 선지 · 오답 ----------
assert len(set(CH)) == 5 and {CH[i + 1] - CH[i] for i in range(4)} == {2} and it['ans'] == 1     # 오름차순, 공차 2, 정답 ①
w1 = gp.subs({p: s2[0][p], x: 1})                                       # -2: 갈래 (ii)를 범위 확인 없이
w2 = 2*f.subs({p: P0, t: 1})                                            # 0: g'(x)=2f(x)
w3 = -ans                                                               # 4: 두 적분의 부호를 바꿈
assert w3 == (sp.integrate(f, (t, x, a)) - sp.integrate(f, (t, -a, x))).subs({p: P0, a: A0, x: 1})
w4 = -w1                                                                # 2: 갈래 (ii) + 부호
assert [w1, w2, w3, w4] == [-2, 0, 4, 2] == [int(v) for v in it['wrongs']]
for w in it['wrongs']: assert sp.Integer(w) in CH and sp.Integer(w) != ans
assert set(CH) == {ans, w1, w2, w3, w4}
nums = {int(n) for n in re.findall(r'-?\d+', re.sub(r"\\[a-zA-Z]+|&[a-z]+;|<[^>]+>|\^\d", ' ', full))}
assert nums == {-1, 1, 0, 108, 90}, nums
assert ans not in nums and -ans not in nums and ans != 21
print('정답이 본문의 수·원문 답과 같지 않음 OK')
print("정답 = ① -4, 선지 등차(공차 2, 오름차순), 오답 -2(갈래 (ii))·0(g'=2f)·4(부호)·2(갈래 (ii)+부호) 선지 안 OK")

# ---------- 조건 빼 보기 ----------
# g(a)=108: 빼면 최솟값 90인 (p, a)가 한없이 많음
alt = []
for av in (2, 4):
    pv = sp.solve(sp.Eq(p*(av**2 - 3)*(av**2 + 1)/2, MN), p)[0]          # (i) 최솟값 = p(a^2-3)(a^2+1)/2
    assert pv > 0 and abs(true_min(float(pv), float(av)) - MN) < 1e-9
    alt.append((av, pv, gp.subs({p: pv, x: 1})))
assert sp.expand(g_in.subs(x, sp.sqrt(3)) - p*(a**2 - 3)*(a**2 + 1)/2) == 0
assert len({v for _, _, v in alt} | {ans}) == 3
print(f"ABLATION 18 g(a)=108: 필요(빼면 (a, p)={[(str(u), str(v)) for u, v, _ in alt]}도 되어 g'(1)이 {[str(w) for _, _, w in alt]})")
alt = []
for av in (2, 4):
    pv = R(3, 2)*GA/(av**2*(av**2 - 3))
    assert true_min(float(pv), float(av)) is not None
    alt.append((av, pv, gp.subs({p: pv, x: 1})))
assert len({v for _, _, v in alt} | {ans}) == 3
print(f"ABLATION 18 최솟값 90: 필요(빼면 (a, p)={[(str(u), str(v)) for u, v, _ in alt]}도 되어 g'(1)이 {[str(w) for _, _, w in alt]})")
# f(-1)=f(1)=0: 빼고 y축 대칭인 이차함수 f=pt^2+q로 두면 계수가 하나 남음(예: a=3에서 다른 f)
fq = p*t**2 + q
gq = sp.expand(sp.integrate((x - t)*fq, (t, -a, x)) + sp.integrate((t - x)*fq, (t, x, a)))
av = 2
sq = sp.solve([gq.subs({x: a}).subs(a, av) - GA, (gq.subs(a, av).subs(x, sp.sqrt(-3*q/p))) - MN], [p, q], dict=True)
sq = [s for s in sq if s[p] > 0 and s[q] < 0 and -3*s[q]/s[p] < av**2]
assert sq, sq
v_alt = (2*sp.integrate(fq, (t, 0, 1))).subs(sq[0])
assert v_alt != ans
print(f"ABLATION 18 f(-1)=f(1)=0: 필요(빼면 예컨대 a=2, f(x)={sp.expand(fq.subs(sq[0]).subs(t, x))}도 g(a)=108, 최솟값 90이고 g'(1)={v_alt})")
# 양수: a<0이면 적분의 방향이 바뀌어 f의 부호만 바뀐 같은 g
gneg = -(sp.integrate((x - t)*(-3*t**2 + 3), (t, -3, x)) + sp.integrate((t - x)*(-3*t**2 + 3), (t, x, 3)))   # a=-3: ∫_3^{-3} = -∫_{-3}^{3}, f=-3x^2+3, -3<=x<=3
assert sp.expand(gneg - fin) == 0
print("ABLATION 18 양수 a: 필요(빼면 a=-3, f(x)=-3x^2+3도 같은 g를 주어 a와 f가 하나로 정해지지 않음. 구간 [-a, a]를 바르게 쓰는 단서)")
# 구간 끝 a(문자): 원문처럼 1로 두면 조건에 맞는 f가 없음
s_fix = sp.solve([R(2, 3)*p*1*(1 - 3) - GA], [p], dict=True)[0][p]
assert s_fix < 0 and abs(true_min(float(s_fix), 1.0) - MN) > 1
print(f"ABLATION 18 구간 끝 a: 필요(원문처럼 a=1로 두면 g(1)=108에서 p={s_fix}, 최솟값 {sp.nsimplify(true_min(float(s_fix), 1.0))}≠90)")

# ---------- 원문 원리 줄 시험(①형: 불통이어야 함) ----------
# 원문 줄: x=0 필요조건으로 계수의 비, 구간 밖에서 상수인 g의 값 하나로 계수 결정.
# 변형: x=0을 대입해도 조건이 없고(g(0)은 값일 뿐), 구간 밖 g는 상수가 아니며(기울기 B≠0), g(a)=108만으로는 (p, a)가 한 줄로 남는다
assert sp.expand(sp.diff(g_rt, x) - B) == 0 and B.subs({p: P0, a: A0}) == 36
assert sp.solve(sp.Eq(sp.Rational(2, 3)*p*a**2*(a**2 - 3), GA), p)[0].free_symbols == {a}
# 원문처럼 '구간 밖에서 g는 상수'로 보고 g(a)=∫f로 두면(최솟값 식과 연립) a가 무리수가 되어 선지의 값에 닿지 않음
ya = sp.symbols('ya', positive=True)
bad1 = sp.solve([sp.Rational(2, 3)*p*ya*(ya**2 - 3) - GA, GA - p*(ya**2 - 3)**2/6 - MN], [p, ya], dict=True)
assert bad1 and all(not s[ya].is_rational for s in bad1)
print('원문 원리 줄(x=0 필요조건 + 구간 밖 상수): x=0 조건 없음 · 구간 밖 기울기 36≠0 · g(a)=108만으로는 정해지지 않음(불통) OK')

# ---------- 문장 길이 ----------
def plain(s): return html.unescape(re.sub(r'<[^>]+>', '', s))
Lo = len(plain(F.I['I43'][0])); Lm = len(plain(full))
print(f'문장 길이: 원문 {Lo}자, 변형 {Lm}자')
assert Lm >= Lo, (Lo, Lm)

# ---------- 원문 · 인쇄 N제 골격 ----------
import dupcheck as DC
sk = lambda s_: set(DC.shingles(DC.skel(DC.norm(s_))))
A_ = sk(full); B2 = sk(F.I['I43'][0])
jd = len(A_ & B2) / len(A_ | B2)
print(f'원문 골격 유사도 {jd:.2f} (관문 0.60 미만)')
assert jd < 0.60
md = open('/home/user/Finale/output/N제/미적분1_기말_N제_06_부정적분과정적분.md').read()
sec = md.split('## I43 (부교재', 1)[1].split('\n## ', 1)[0]
nje = re.findall(r'\*\*(2\d\d)\.\*\*(.*?)(?=\n\n\*\*2\d\d\.\*\*|\Z)', sec, re.S)
assert [n for n, _ in nje] == ['293', '294', '295', '296', '297', '298'], [n for n, _ in nje]
for n, body in nje:
    C_ = sk(body); j2 = len(A_ & C_) / len(A_ | C_)
    print(f'  N제 {n}: 골격 {j2:.2f}')
    assert j2 < 0.60, (n, j2)
    assert 'xg(x)' in body or '(x-1)g(x)' in body
    assert '_{-a}' not in body and '최솟값' not in body and "g'(" not in body
print("인쇄 N제 I43(293–298): 골격 0.60 미만, 모두 x를 곱한 꼴 · 구간 끝 문자·최솟값 조건·g'(1) 없음 OK")
print('ALL OK')
