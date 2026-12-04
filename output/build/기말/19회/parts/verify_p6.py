# -*- coding: utf-8 -*-
# A18 2판 (19회 18번 후보, 원문 I34, db_ref 'I34 킬러 설계A') 검증
# 원문 풀이 · 꼴 8가지 × x=a의 자리 3가지 전수 조사 · 정답 유일 · 선지 등차 · 갈래별 값 · 오답 경로 · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x, a, C = sp.symbols('x a C', real=True)
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'I34' and it['ans'] == 1 and it['db_ref'] == 'I34 킬러 설계A'
assert it['core']['axis'] == '②' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['level'] == '최상' and it['bunseok'] is False and '함정 추가' not in it['vtype']
assert set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}          # 분담표: 계수 ●
assert [c[0] for c in it['cond']] == ['가', '나', '다'] and 'bogi' not in it and 'after' not in it
assert it['body'].rstrip().endswith('값은?') and it['body'].startswith('도함수가 실수 전체의 집합에서 연속인 함수') and '사잇값 정리' in it['sol']
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for w_ in ('오직', '이러한', '이와 같은', '<img', '<br', '<div', '가능한 모든', '값의 합', '개수', '실근', '넓이'):
    assert w_ not in full, w_
for _, c_ in it['cond']:
    assert '<' not in c_ and '>' not in c_
plain = lambda s: re.sub(r'<[^>]+>', '', s)
assert len(plain(full)) >= len(plain(F.I['I34'][0]))

# ---------- 원문 I34 ----------
fo = x**2 - x + C
Co = sp.solve(sp.integrate(fo, (x, 0, 1)) - sp.integrate(fo, (x, 0, 2)), C)[0]
assert fo.subs({C: Co, x: 2}) == sp.Rational(7, 6) and F.I['I34'][2] == '④' and F.I['I34'][1][3] == r'\dfrac76'
print('원문 I34: f=x^2-x-5/6, f(2)=7/6 (④) OK')

# ---------- 변형 ----------
A0, B0 = 9, 7
assert r"a(3x^2-6x)f'(x)" in it['cond'][0][1] and 'f(0)=9' in it['cond'][1][1] and 'f(a)=7' in it['cond'][1][1] and r'f(3)' in it['body']
c = lambda t: t**3 - 3*t**2
assert sp.expand(sp.diff(a*c(x), x) - a*(3*x**2 - 6*x)) == 0 and sp.solve(3*x**2 - 6*x, x) == [0, 2]
def shape(tp, t, reg):
    """꼴 tp=(l,m,r)(1: 삼차 조각, 0: 평평)에서 {f(t)-f(0)}/a. reg: t가 있는 구간(0: t<=0, 1: 0<=t<=2, 2: t>=2). x=0, 2에서 이음."""
    l, m, r = tp
    if reg == 0: return c(t) if l else 0
    if reg == 1: return c(t) if m else 0
    return (c(2) if m else 0) + ((c(t) - c(2)) if r else 0)
REG = [(-sp.oo, 0), (0, 2), (2, sp.oo)]
TYPES = [(l, m, r) for l in (0, 1) for m in (0, 1) for r in (0, 1)]
for tp in TYPES:                                                          # 이음 확인
    assert shape(tp, 0, 0) == shape(tp, 0, 1) and shape(tp, 2, 1) == shape(tp, 2, 2)
def candidates(B=B0, A=A0):
    out = set()
    for tp in TYPES:
        for reg, (lo, hi) in enumerate(REG):
            e = sp.expand(a*shape(tp, a, reg) - (B - A))                  # f(0)=A, f(a)=B
            if not e.has(a): assert e != 0; continue
            for rt in sp.real_roots(sp.Poly(e, a)):
                if rt != 0 and lo <= rt <= hi:
                    out.add((tp, sp.nsimplify(rt) if rt.is_rational else rt))
    return out
cand = candidates()
f3 = lambda tp, av: sp.nsimplify(A0 + av*shape(tp, sp.Integer(3), 2)) if sp.sympify(av).is_rational else sp.N(A0 + av*shape(tp, sp.Integer(3), 2), 6)
print('(가)(나)를 만족시키는 (꼴, a, f(3)):', sorted([(tp, sp.N(av, 4), f3(tp, av)) for tp, av in cand], key=str))
assert {tp for tp, _ in cand} == {(0, 1, 0), (0, 1, 1), (1, 1, 0), (1, 1, 1)}
# (다): 삼차 조각이 끝에 있으면 한쪽으로 한없이 커지거나 작아짐 → 양 끝이 평평해야 함. 수치로도 확인
both = lambda tp: tp[0] == 0 and tp[2] == 0
for tp, av in cand:
    far = [float(A0 + av*shape(tp, sp.Integer(t), 0 if t <= 0 else 2)) for t in (-10**3, 10**3)]
    assert (max(abs(v) for v in far) < 10**3) == both(tp)
sol = [(tp, av) for tp, av in cand if both(tp)]
assert sol == [((0, 1, 0), 1)]
tp, av = sol[0]
h = a**4 - 3*a**3 + 2
assert h.subs(a, 1) == 0 and sp.factor(sp.diff(h, a)) == a**2*(4*a - 9)   # 0<a<2에서 감소 → 근 하나
assert sp.solve(sp.Eq(9 - 4*a, 7), a) == [sp.Rational(1, 2)]              # a>=2로 보면 a=1/2, 모순
ansv = f3(tp, av)
CH = [sp.Integer(v) for v in it['choices']]
assert CH[it['ans'] - 1] == ansv and it['ans'] == 1
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] > 0
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
fmax = max(float(A0 + av*shape(tp, sp.Rational(i, 50), 1)) for i in range(0, 101)); fmin = min(float(A0 + av*shape(tp, sp.Rational(i, 50), 1)) for i in range(0, 101))
assert (fmax, fmin) == (9.0, float(ansv))
print('정답 유일: 꼴', tp, ', a =', av, '→ 선지', it['ans'])
# 갈래별 값
assert f3((1, 1, 1), 1) == 9 and f3((0, 1, 1), 1) == 9 and it['choices'][4] == '9'          # 다항식 꼴 · 오른쪽 끝 삼차 → ⑤
assert B0 == 7 and it['choices'][2] == '7'                                                  # a>=2로 보고 f(3)=f(a) → ③
assert f3((1, 1, 0), 1) == ansv                                                             # 왼쪽 끝만 삼차: (다)에 어긋나지만 값은 같음(약점으로 기록)
assert ansv not in (3, 6, 0, 9, 7, 2, 1)
print('오답 경로: 다항식 꼴 → ⑤ / a>=2로 보고 범위 확인을 건너뜀 → ③ / ②④는 채움')
# ---------- 조건 빼 보기 ----------
vals = sorted({f3(t_, a_) for t_, a_ in cand if sp.sympify(a_).is_rational})
assert len(vals) == 2
print('ABLATION 18 (다): 필요(빼면 f(3)이 둘로 갈림:', vals, ')')
print('ABLATION 18 f(0)=9: 필요(빼면 왼쪽 평평한 값이 정해지지 않음)')
print('ABLATION 18 f(a)=7: 필요(빼면 a가 정해지지 않음)')
c2 = [(t_, a_) for t_, a_ in candidates(B=1) if both(t_)]
assert c2 == [((0, 1, 0), 2)] and f3(*c2[0]) != ansv
print('ABLATION 18 f(a)의 값: 필요(1로 바꾸면 a=2, 값이 달라짐)')
print("ABLATION 18 도함수가 연속: 필요(바뀌는 자리를 x=0, 2로 묶는 근거)")
print('ALL OK')
