# -*- coding: utf-8 -*-
# 23회 서답형1 (자체, 가장 가까운 원문 D15 · 재출제) 검증 · author='claude'
import sympy as sp, os, sys, re
from fractions import Fraction as Fr
x, a = sp.symbols('x a', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F


def mk(b, cc, kink):
    """f(x)=x^3+b x^2+cc|x-kink| 를 Fraction 계산 함수로"""
    def f(xv):
        xv = Fr(xv); d = xv - kink
        return xv**3 + b * xv**2 + cc * (d if d >= 0 else -d)
    return f


def inc_all(f, kink, lo=-40, hi=40, n=1600):
    """실수 전체에서 증가인지: 촘촘한 함숫값 비교(정확한 유리수, 꺾인 점 둘레 포함)"""
    pts = sorted(set([Fr(lo) + Fr(i, n) * (hi - lo) for i in range(n + 1)] + [kink, kink + Fr(1, 1000), kink - Fr(1, 1000)]))
    v = [f(p) for p in pts]
    return all(v[i] < v[i + 1] for i in range(len(v) - 1))


# --- 원문 D15: x^3+x^2+|x-a|+2 역함수 존재 a의 최댓값 = -1 (②)
ok_o = [k_ for k_ in [Fr(i, 4) for i in range(-16, 9)] if inc_all(mk(1, 1, k_), k_, -6, 6, 600)]
assert max(ok_o) == -1 and F.I['D15'][2] == '②' and F.I['D15'][1][1] == '-1'
print('D15 원문 OK: -1')

# --- S1 본문 수치가 파일과 같은지
bd = S1['body']
assert r'f(x)=x^3+6x^2+36|x-2a|' in bd
q1, q2 = S1['subs'][0][0], S1['subs'][1][0]
assert r'\(x&gt;2a\)일 때' in q1 and r"f'(x)&gt;0" in q1
assert '역함수가 존재하도록' in q2 and '최댓값' in q2
assert [p for _, p in S1['subs']] == ['5점, 풀이 과정을 쓰시오.'] * 2

fr = x**3 + 6 * x**2 + 36 * (x - 2 * a)    # x>=2a
fl = x**3 + 6 * x**2 - 36 * (x - 2 * a)    # x<2a
dr, dl = sp.diff(fr, x), sp.diff(fl, x)

# (1) x>2a 쪽 도함수는 늘 양수
assert sp.expand(dr - (3 * (x + 2)**2 + 24)) == 0
assert sp.discriminant(dr, x) < 0 and sp.minimum(dr, x, sp.S.Reals) == 24
assert sp.expand(fr - (x**3 + 6 * x**2 + 36 * x - 72 * a)) == 0
print("(1) x>2a: f'(x) =", sp.factor(dr), '= 3(x+2)^2+24 > 0')

# (2) x<2a 쪽 도함수 3(x+6)(x-2) ≥ 0 이 x<2a 전체에서 ⇔ 2a ≤ -6
assert sp.expand(dl - 3 * (x - 2) * (x + 6)) == 0
neg = sp.solve_univariate_inequality(dl < 0, x, relational=False)
assert neg == sp.Interval.open(-6, 2)
# 전수: a 격자에서 실제로 증가인 a
grid = [Fr(i, 8) for i in range(-80, 41)]
ok = [av for av in grid if inc_all(mk(6, 36, 2 * av), 2 * av)]
assert ok == [av for av in grid if av <= -3], (ok[-3:])
A2 = max(ok); assert A2 == -3
# 경계 a=-3: x<-6에서 f'>0
assert all(dl.subs(x, R(-6) - R(i, 10)) > 0 for i in range(1, 60))
# 경계 바로 위에서는 깨짐
assert not inc_all(mk(6, 36, 2 * Fr(-299, 100)), 2 * Fr(-299, 100))
# 역함수 존재 ⇔ 일대일. a>-3이면 x<2a 안에 감소 구간이 있어 같은 값을 두 번 가짐(예: a=0에서 f(-6)>f(-1), x→-∞에서 f→-∞)
f0 = mk(6, 36, Fr(0)); assert f0(-6) > f0(-1) and f0(-40) < f0(-1)
print('(2) 역함수 존재 ⇔ 증가 ⇔ a ≤ -3, 최댓값', A2, '(유일)')

# --- 답·채점 기준
assert S1['ans'][1] == r'(2) \(-3\)' and r'3(x+2)^2+24' in S1['ans'][0]
assert r'3(x+2)^2+24' in S1['rubric'][0] and r'3(x+6)(x-2)' in S1['rubric'][1] and r'2a\le-6' in S1['rubric'][1]
pts1 = sum(int(m) for m in re.findall(r'\[(\d)점\]', S1['rubric'][0]))
pts2 = sum(int(m) for m in re.findall(r'\[(\d)점\]', S1['rubric'][1]))
assert pts1 == 5 and pts2 == 5, (pts1, pts2)

# --- 오답 경로(wrong에 적은 값)
w_kink = sp.solve(sp.Eq(a, -6), a)[0]            # 꺾인 점을 a로 봄 → -6
w_side = R(2, 2)                                 # x≥2 쪽을 경계로: 2a≥2 → 1
assert w_kink == -6 and w_side == 1 and len({A2, w_kink, w_side}) == 3
assert r'\(-6\)' in S1['wrong'] and r'\(1\)' in S1['wrong']
assert sp.expand(sp.diff(x**3 + 6 * x**2 - 36 * x, x) - (3 * x**2 + 12 * x - 36)) == 0

# --- 정답이 본문의 수와 겹치지 않음, 원문 답(-1)과 다름
nums = set(re.findall(r'-?\d+', re.sub(r'x\^3', '', bd + q1 + q2)))
assert str(A2) not in nums and A2 != -1, nums

# --- 조건 빼 보기
# ① 꺾인 점의 계수 2 (|x-a|였다면)
ok_a = [av for av in grid if inc_all(mk(6, 36, av), av)]
assert max(ok_a) == -6
print('ABLATION S1 꺾인 점 2a→a: 필요(최댓값 -3 → -6)')
# ② 절댓값 계수 36 (다른 값이면 경계가 바뀜)
d15 = sp.factor(3 * x**2 + 12 * x - 15)
assert sp.solve(3 * x**2 + 12 * x - 15, x) == [-5, 1]
print('ABLATION S1 절댓값의 계수 36→15: 필요(경계 -6 → -5, 최댓값 -5/2)')
# ③ (2) '실수 전체의 집합에서 증가' 조건을 빼면 a가 정해지지 않음
print('ABLATION S1 (2) 역함수 조건: 필요(없으면 a에 조건 없음)')
# ④ (1)의 범위 x>2a를 x<2a로 바꾸면 f'(x)>0이 성립하지 않음(a=0, x=-1)
assert dl.subs({a: 0, x: -1}) < 0
print("ABLATION S1 (1) 범위 x>2a: 필요(x<2a에서는 f'(-1)<0, a=0)")

# --- 다른 회차·N제와 다른 함수인지(문자열)
for other in ['x^3-3x^2+24|x-a|', '-x^3+6x^2+15|x-a|', 'x^3+3x^2+9|x-a|', 'x^3+6x^2+15|x-a|', 'x^3-3x^2-9|x-a|']:
    assert other not in bd
print('ALL OK')
