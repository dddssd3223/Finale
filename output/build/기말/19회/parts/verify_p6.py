# -*- coding: utf-8 -*-
# A18 (19회 18번 후보, 원문 I34, db_ref 'I34 킬러 설계A') 검증
# 원문 풀이 · 꼴 × 자리 전수 조사 · 정답 유일 · 선지 등차 · 갈래별 값 · 오답 경로 · 조건 빼 보기 · 형식
import os, re, sys
import sympy as sp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F
x, a, k, C = sp.symbols('x a k C', real=True)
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
for _, c in it['cond']:
    assert '<' not in c and '>' not in c
plain = lambda s: re.sub(r'<[^>]+>', '', s)
print('본문 길이', len(plain(full)), '원문', len(plain(F.I['I34'][0])))

# ---------- 원문 I34 ----------
fo = x**2 - x + C
Co = sp.solve(sp.integrate(fo, (x, 0, 1)) - sp.integrate(fo, (x, 0, 2)), C)[0]
assert fo.subs({C: Co, x: 2}) == sp.Rational(7, 6) and F.I['I34'][2] == '④' and F.I['I34'][1][3] == r'\dfrac76'
print('원문 I34: f=x^2-x-5/6, f(2)=7/6 (④) OK')

# ---------- 변형: 꼴 × 자리 전수 ----------
A0, B0, S = 4, -8, 2
assert r"a(x-2)f'(x)" in it['cond'][0][1] and r"f(0)=4" in it['cond'][1][1] and r"f(a)=-8" in it['cond'][1][1]
par = a/2*(x - S)**2 + k
assert sp.simplify(sp.diff(par, x) - a*(x - S)) == 0
def val(t, x0, av, kv):
    """꼴 t(P: 모두 포물선, R: x>=2만 포물선, L: x<=2만 포물선)의 f(x0)"""
    on = t == 'P' or (t == 'R' and x0 >= S) or (t == 'L' and x0 <= S)
    return (sp.Rational(av)/2*(x0 - S)**2 if on else 0) + kv
def candidates(A=A0, B=B0):
    out = []
    for t in 'PRL':
        k0 = sp.solve(sp.Eq((a/2*(0 - S)**2 if t in 'PL' else 0) + k, A), k)[0]    # f(0)=A  (0<2)
        for side in ('le', 'gt'):                                                    # a<=2 / a>2 (a=2는 두 식이 같음)
            on = t == 'P' or (t == 'R' and side == 'gt') or (t == 'L' and side == 'le')
            eq = sp.expand((a/2*(a - S)**2 if on else 0) + k0 - B)
            if eq == 0: raise SystemExit('정해지지 않음')
            if eq.free_symbols == set(): continue
            for r in sp.real_roots(sp.Poly(eq, a)):
                r = sp.nsimplify(r)
                if r == 0: continue
                if (side == 'le' and r <= S) or (side == 'gt' and r > S):
                    out.append((t, r, k0.subs(a, r)))
    return sorted(set(out), key=str)
cand = candidates()
print('(가)(나)를 만족시키는 (꼴, a, k):', cand)
assert set(cand) == {('P', -2, 8), ('L', -2, 8), ('L', 6, -8)}
assert sp.factor(a**3 - 4*a**2 + 24) == (a + 2)*(a**2 - 6*a + 12) and sp.discriminant(a**2 - 6*a + 12, a) < 0
# 상수함수(a=0 포함)는 f(0)=f(a)라 (나)에 맞지 않음. R 꼴은 후보가 없음
assert not [c for c in cand if c[0] == 'R']
hasmin = lambda c: c[1] > 0                                               # 포물선 조각이 아래로 볼록일 때만 최솟값
sol = [c for c in cand if hasmin(c)]
assert sol == [('L', 6, -8)]
t, av, kv = sol[0]
# 수치 확인: 최솟값 존재 여부
import math
for c in cand:
    vals = [float(val(c[0], sp.Rational(i, 4), c[1], c[2])) for i in range(-400, 401)]
    assert (min(vals) >= float(c[2]) - 1e-9) == hasmin(c)
ansv = val(t, 1, av, kv)
CH = [sp.Integer(v) for v in it['choices']]
assert ansv == -5 and CH[it['ans'] - 1] == ansv and it['ans'] == 1
d = [CH[i + 1] - CH[i] for i in range(4)]; assert len(set(CH)) == 5 and len(set(d)) == 1 and d[0] > 0
assert all(w in it['choices'] for w in it['wrongs']) and it['choices'][it['ans'] - 1] not in it['wrongs']
assert val(t, 0, av, kv) == A0 and val(t, av, av, kv) == B0
print('정답 유일: 꼴 L, a =', av, ', k =', kv, '→ f(1) =', ansv, '→ 선지', it['ans'])
# 갈래별 값
assert val('P', 1, -2, 8) == 7 and val('L', 1, -2, 8) == 7 and '7' == it['choices'][4]
assert A0 == 4 and '4' == it['choices'][3]                               # 왼쪽이 평평한 꼴: f(1)=f(0)
assert kv + av*1 == -2 and '-2' == it['choices'][1]                       # 1/2 빠뜨림
print('오답 경로: 다항식 꼴 · L(a=-2) → 7(⑤) / 왼쪽 평평 → 4(④) / 1/2 빠뜨림 → -2(②)')
assert ansv not in (2, 0, 4, -8, 1, 6, 8, -2)                             # 본문 수 · 중간값과 다름
# ---------- 조건 빼 보기 ----------
print('ABLATION 18 (다): 필요(빼면 f(1) =', sorted({val(c[0], 1, c[1], c[2]) for c in cand}), ')')
assert len({val(c[0], 1, c[1], c[2]) for c in cand}) == 2
print('ABLATION 18 f(0)=4: 필요(빼면 꼴 L, a>=2에서 k=-8이고 a가 정해지지 않음)')
print('ABLATION 18 f(a)=-8: 필요(빼면 2a+k=4만 남아 a가 정해지지 않음)')
c2 = candidates(B=-10); s2 = [c for c in c2 if hasmin(c)]
assert s2 and all(val(c[0], 1, c[1], c[2]) != ansv for c in s2)
print('ABLATION 18 f(a)의 값: 필요(-10으로 바꾸면', s2, ')')
# 'x=1에서 바뀌는' 함수(x<=1에서 a/2(x-2)^2+K, x>=1에서 a/2+K)는 f(0)=4, f(a)=-8에서 a=8이 나오지만 x=1에서 꺾여 미분가능하지 않다
K = sp.symbols('K')
s3 = sp.solve([2*a + K - 4, a/2 + K + 8], [a, K])
assert s3[a] == 8 and sp.diff(a/2*(x - 2)**2, x).subs({a: 8, x: 1}) != 0          # 왼쪽 미분계수 -8, 오른쪽 0
print("ABLATION 18 도함수가 연속: 필요(바뀌는 자리를 x=2로 묶는 근거. x=1에서 바뀌는 a=8 함수는 x=1에서 미분가능하지 않아 다른 답이 되지는 않음)")
print('ALL OK')
