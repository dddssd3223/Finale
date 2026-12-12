# -*- coding: utf-8 -*-
# 서답형1 (자체, J15 방향) 검증 · author='claude'
import sympy as sp, os, sys, re
x, a = sp.symbols('x a', positive=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# --- 원문 J15: 한 변 3, 등비 → a=7/2, 12a=42
o1 = sp.Rational(9, 2) / a; o2 = sp.integrate(x**2 / a, (x, 0, 3)); o3 = 9 - o1 - o2
assert sp.simplify(o2 - 9 / a) == 0
ro = [r for r in sp.solve(sp.Eq(o2**2, o1 * o3), a) if r > 3]
assert ro == [sp.Rational(7, 2)] and 12 * ro[0] == 42 and F.I['J15'][2] == '42'
print('J15 원문 OK: 42')

# --- S1 본문 수치
b = S1['body']
for s_ in [r'a&gt;4', r'y=ax', r'y=\dfrac1ax^2', r'\mathrm{A}(4,\,0)', r'\mathrm{B}(4,\,4)', r'\mathrm{C}(0,\,4)']:
    assert s_ in b, s_
assert r'S_3=2S_2' in S1['subs'][1][0]
side = 4

def areas(av, s=side):
    """실제 넓이(일반 a>0, 한 변 s): 직선은 a>1에서 BC, 곡선은 a>=s에서 AB와 만남"""
    av = sp.nsimplify(av)
    assert av > 1
    T1 = sp.Rational(1, 2) * s * s / av                        # 직선·y축·BC
    if av >= s:
        T2 = sp.integrate(x**2 / av, (x, 0, s))
    else:                                                       # 곡선이 BC로 나감 (x=sqrt(s*a))
        xc = sp.sqrt(s * av)
        T2 = sp.integrate(x**2 / av, (x, 0, xc)) + s * (s - xc)
    return T1, T2, s * s - T1 - T2

# (1) a>4 에서 기하 확인 + 식
xs_line = sp.solve(sp.Eq(a * x, side), x); assert xs_line == [4 / a]          # BC와 교점 (4/a, 4), 0<4/a<1<4
assert sp.simplify((x**2 / a).subs(x, side) - 16 / a) == 0                     # AB 위 (4, 16/a), 16/a<4
assert sp.solve(sp.Eq(a * x, x**2 / a), x) == [a**2]                          # 직선·곡선 다른 교점 x=a^2>16 → 정사각형 안에서 직선이 위
T1 = sp.Rational(1, 2) * 4 * (4 / a)
T2 = sp.integrate(x**2 / a, (x, 0, 4))
assert sp.simplify(T1 - 8 / a) == 0 and sp.simplify(T2 - sp.Rational(64, 3) / a) == 0
for av in [sp.Rational(9, 2), 5, 7, 20]:
    assert areas(av)[:2] == (T1.subs(a, av), T2.subs(a, av))
print('S1 (1) OK: S1=8/a, S2=64/(3a)')

# (2) S3=2S2, a>4 에서 해 하나
T3 = 16 - T1 - T2
assert sp.simplify(T3 - (16 - sp.Rational(88, 3) / a)) == 0
sol = [r for r in sp.solve(sp.Eq(T3, 2 * T2), a) if r > 4]
assert sol == [sp.Rational(9, 2)], sol
A_ = sol[0]
assert areas(A_)[2] == 2 * areas(A_)[1]
assert sp.simplify((T1 + 3 * T2) - 72 / a) == 0                               # 빠른 풀이
print('S1 (2) OK: a=9/2')

# 1<a<=4 (곡선이 BC로 나감)에서 실제 넓이로 세운 S3=2S2의 해 없음 → 답 하나
g = lambda av: (lambda t: t[2] - 2 * t[1])(areas(av))
vals = [sp.N(g(sp.Rational(k, 100))) for k in range(101, 401)]
assert all(v < 0 for v in vals), max(vals)
u = sp.symbols('u', positive=True)  # u=sqrt(a), 1<u<=2: S3-2S2 = 16u - 8/u^2 - 32 → u에 대해 증가, u=2에서 -2<0
expr = 16 * u - 8 / u**2 - 32
assert sp.simplify(sp.diff(expr, u)) == 16 + 16 / u**3 and expr.subs(u, 2) == -2
print('1<a<=4 에서 해 없음 OK')

assert S1['ans'] == [r'(1) \(S_1=\dfrac8a\), \(S_2=\dfrac{64}{3a}\)', r'(2) \(a=\dfrac92\)']
txt = b + ''.join(q[0] for q in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'<[^>]+>', '', txt)))
assert nums <= {'1', '2', '3', '4', '0'}, nums
assert '9' not in nums and '8' not in nums and '64' not in nums          # 정답 수가 본문 수와 겹치지 않음

# 오답 값
w1 = [r for r in sp.solve(sp.Eq(16 - T2, 2 * T2), a)]; assert w1 == [4]                          # S1 누락 → a=4 (a>4에 어긋남)
w2 = sp.solve(sp.Eq(16 - T1 - 64 / a, 2 * 64 / a), a); assert w2 == [sp.Rational(25, 2)]           # 1/3 빠뜨림
w3 = sp.solve(sp.Eq(7 * T1, 16), a); assert w3 == [sp.Rational(7, 2)]                             # 원문 공비 2 습관
assert sp.simplify(T2 / T1) == sp.Rational(8, 3)                                                    # 한 변 4에서는 S2=2S1 아님
for w in [r'a=4', r'\dfrac{25}2', r'S_1=8a', r'\dfrac72']: assert w in S1['wrong'], w
print('오답 OK: 4, 25/2, 8a, 7/2')

# 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
abl("'S_3=2S_2'", '필요(유일한 조건식; 빼면 a가 정해지지 않음)')
c1 = sp.solve(sp.Eq(T3, T2), a); assert c1 == [sp.Rational(19, 6)] and c1[0] < 4
abl("S_3=2S_2의 계수 2", '필요(1로 바꾸면 a=19/6<4로 답 없음)')
abl("a>4", '필요(정의 조건: a<=4이면 곡선이 선분 AB와 만나지 않아 S2가 정의되지 않음. S1 누락 실수 a=4를 걸러 냄. 1<a<=4 실제 넓이로도 해 없음 확인)')
r3 = [r for r in sp.solve(sp.Eq(o3, 2 * o2), a) if r > 3]; assert r3 == [sp.Rational(7, 2)]
abl("한 변 4", '필요(원문 한 변 3이면 a=7/2로 바뀜)')

# 그림 파일
for pth in [os.path.join(HERE, 'fig_S1.svg'), os.path.join(HERE, '..', 'fig_S1.svg'), os.path.join(HERE, '..', 'figs', 'figS1.py')]:
    assert os.path.exists(pth), pth
assert open(os.path.join(HERE, 'fig_S1.svg'), 'rb').read() == open(os.path.join(HERE, '..', 'fig_S1.svg'), 'rb').read()
assert '<img src="fig_S1.svg"' in b

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q[1] for q in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v) for v in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 J15)' and S1['key'] == 'J15' and S1['bunseok'] is False
assert '이러한' not in txt and '이와 같은' not in txt
flds = [b] + [q[0] for q in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert b.count('<div') == 1 and '<div class="fig">' in b
assert not re.search(r'\n[ \t]+\S', b) and '\n' not in b     # 들여쓴 줄 없음
for bad in ['D33', 'D34', 'D37', 'D39', 'D41', 'D49', 'D50', 'D51', 'D52', 'D57', 'D58', 'D60', 'D63', 'D65', 'D67', 'D68', 'M65']:
    assert bad not in S1['note'] + S1['precedent'] + S1['key'] + S1['var'], bad
print('ALL OK')
