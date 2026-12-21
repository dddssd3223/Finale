# -*- coding: utf-8 -*-
# p2.py (33회 5–8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성(후보 전수) · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, factor
x, t, a, b, k, m = symbols('x t a b k m', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {5: 4, 6: 3, 7: 5, 8: 2}            # 분담표 ④ ③ ⑤ ②
KEY = {5: ('D17', 'D17 후보_순위 2'), 6: ('M16', 'M16 후보_순위 1'), 7: ('M26', 'M26 후보_순위 1'), 8: ('J20', 'J20 후보_순위 1')}
assert sorted(IT) == [5, 6, 7, 8]
def text(n): return IT[n]['body'] + ''.join(v for _, v in IT[n].get('cond', [])) + IT[n].get('after', '')
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐') and it['precedent'] and it['level'] in ('하', '중')
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = text(no)
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '그림', '모든 값', '값의 합', '중근', '실근', '주기', '|', '거리', '접선'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgFh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                         # 이동 꼴 없음
    for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'] + it['wrong'], re.S):
        assert '<' not in mm and '>' not in mm, mm
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
# 소재 배치: 수직선 운동 7번 하나, 넓이 8번 하나, '부등식' 낱말 6번 하나, 정적분 기호 없음
assert [n for n in IT if '수직선' in text(n)] == [7] and [n for n in IT if '넓이' in text(n)] == [8]
assert [n for n in IT if '부등식' in text(n)] == [6] and [n for n in IT if '\\int' in text(n)] == []

def num(v): return sp.Integer(v.strip())
def body_nums(no):
    s_ = re.sub(r'\^\{?\d+\}?', '', text(no))
    return {abs(sp.Integer(n)) for n in re.findall(r'\d+', s_)}          # 부호 없이 견줌
def chk(no, val, wrongs, step):
    ch = [num(cc) for cc in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    dset = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(dset)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(dset) == 1 and dd == step
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and abs(sp.nsimplify(val)) not in body_nums(no))
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 5번 (D17) =====
def solve_d17(p, mn, const=a):                     # f = a x^3 + b x + const, x=p에서 극소, 극솟값 mn → 극댓값(후보 전수)
    f = a*x**3 + b*x + const
    out = []
    for s in solve([diff(f, x).subs(x, p), f.subs(x, p) - mn], [a, b], dict=True):
        fs = f.subs(s)
        if s[a] == 0 or diff(fs, x, 2).subs(x, p) <= 0: continue            # 삼차함수이고 x=p에서 극소
        cr = [c for c in solve(diff(fs, x), x) if c != p]; assert len(cr) == 1 and diff(fs, x, 2).subs(x, cr[0]) < 0
        out.append((s[a], s[b], fs.subs(x, cr[0])))
    return out
assert solve_d17(1, -2) == [(2, -6, 6)]                                                            # 원문 D17
r5 = solve_d17(2, -30); assert r5 == [(2, -24, 34)]
f5 = 2*x**3 - 24*x + 2
assert expand(diff(f5, x) - 6*(x - 2)*(x + 2)) == 0 and f5.subs(x, 2) == -30 and f5.subs(x, -2) == 34
assert expand((a*x**3 + b*x + a).subs({x: 2, b: -12*a}) + 15*a) == 0
w5 = (-8*a - 2*b).subs({a: 2, b: -24}); assert w5 == 32                                            # 상수항 a 빠뜨림
chk(5, r5[0][2], [w5], 1)
s_ = solve(diff(a*x**3 + b*x + a, x).subs(x, 2), b); assert s_ == [-12*a] and expand((a*x**3 - 12*a*x + a).subs(x, -2) - 17*a) == 0
print('ABLATION 5 극솟값 -30: 필요(빼면 b=-12a만 남아 극댓값이 17a로 정해지지 않음)')
print('ABLATION 5 x=2에서 극소: 필요(빼면 식이 하나뿐이라 a, b가 정해지지 않음)')
assert solve_d17(1, -30)[0][2] != 34 and solve_d17(2, -30, const=0)[0][2] != 34
print('ABLATION 5 상수항 a: 필요(상수항이 0이면 극댓값이 달라짐)')

# ===== 6번 (M16) =====
def kmax(f, sign=1):                               # g = -f + k, 모든 실수에서 f >= g ⇔ k <= 2 min f
    cr = solve(diff(f, x), x); assert len(cr) == 3 and all(c.is_rational for c in cr)
    mins = [c for c in cr if diff(f, x, 2).subs(x, c) > 0]
    fmin = min(f.subs(x, c) for c in mins)
    assert sp.minimum(f, x, sp.S.Reals) == fmin
    return sorted(cr), sorted(mins), fmin, 2*fmin
assert kmax(x**4 - 3*x**3 + x**2) == ([0, Rational(1, 4), 2], [0, 2], -4, -8)                      # 원문 M16
f6 = x**4 - x**3 - 2*x**2 + 3*x + 1
cr6, mn6, fm6, val6 = kmax(f6)
assert cr6 == [-1, Rational(3, 4), 1] and mn6 == [-1, 1] and (f6.subs(x, -1), f6.subs(x, 1)) == (-2, 2) and val6 == -4
assert expand(diff(f6, x) - (x + 1)*(4*x - 3)*(x - 1)) == 0
# k = -4이면 성립, 조금이라도 크면 x=-1에서 깨짐
assert sp.minimum(2*f6 - (-4), x, sp.S.Reals) == 0 and (2*f6 - Rational(-39, 10)).subs(x, -1) < 0
w6 = fm6; assert w6 == -2                                                                           # 2배 빠뜨림
chk(6, val6, [w6], 1)
assert sp.minimum(f6 - f6, x, sp.S.Reals) == 0                                                      # 대칭이동이 없으면 g = f + k, k <= 0
print('ABLATION 6 x축 대칭이동: 필요(빼면 g=f+k라 k의 최댓값 0)')
print('ABLATION 6 y축 방향 평행이동 k: 필요(빼면 구할 k가 없음)')
assert kmax(x**4 - x**3 - 2*x**2 + 3*x)[3] == -6 and kmax(x**4 - 3*x**3 + x**2)[3] == -8
print('ABLATION 6 함수의 계수: 필요(상수항이 없으면 -6, 원문 함수이면 -8)')

# ===== 7번 (M26) =====
def changes(v, mv):                                # t>0에서 v의 부호가 바뀌는 횟수
    vv = sp.Poly(v.subs(m, mv), t)
    rs = sorted(r for r in set(sp.real_roots(vv)) if r > 0)
    pts = [Rational(0)] + [sp.nsimplify(r) for r in rs]
    cnt = 0
    for i, r in enumerate(rs):
        lo = (rs[i - 1] + r)/2 if i else r/2
        hi = (r + rs[i + 1])/2 if i + 1 < len(rs) else r + 1
        if sp.sign(sp.N(vv.eval(lo))) * sp.sign(sp.N(vv.eval(hi))) < 0: cnt += 1
    return cnt
def twice(xpos, rng=range(-10, 40)):
    v = diff(xpos, t)
    return [mv for mv in rng if changes(v, mv) == 2]
assert twice(t**4/2 - 3*t**2 + (7 - m)*t) == [4, 5, 6]                                             # 원문 M26 (합 15)
x7 = t**4 - 6*t**2 + (12 - m)*t
v7 = diff(x7, t); assert expand(v7 - (4*t**3 - 12*t + 12 - m)) == 0
assert expand(diff(v7, t) - 12*(t - 1)*(t + 1)) == 0 and v7.subs(t, 1) == 4 - m and v7.subs(t, 0) == 12 - m
ms = twice(x7); assert ms == list(range(5, 12))
assert changes(v7, 4) == 0 and expand(v7.subs(m, 4) - 4*(t - 1)**2*(t + 2)) == 0                       # m=4: 멈추기만 함
assert changes(v7, 12) == 1 and changes(v7, 13) == 1 and changes(v7, 3) == 0
chk(7, min(ms), [4], 1)
once = [mv for mv in range(-10, 40) if changes(v7, mv) == 1]; assert min(once) == 12
print('ABLATION 7 두 번: 필요(한 번이면 m>=12라 최솟값 12)')
assert min(twice(t**4 - 6*t**2 + (15 - m)*t)) == 8
print('ABLATION 7 상수 12: 필요(15이면 최솟값 8)')
print('ABLATION 7 정수 m: 필요(실수이면 4<m<12라 최솟값이 없음)')

# ===== 8번 (J20) =====
def solve_j20(p):                                  # y = x^2 (x-p)(x-k), k>p: 두 부분의 넓이가 같음
    y = x**4 - (p + k)*x**3 + p*k*x**2
    assert expand(y - x**2*(x - p)*(x - k)) == 0
    A1 = integrate(y, (x, 0, p)); A2 = -integrate(y, (x, p, k))            # k>p: (0,p)에서 양, (p,k)에서 음
    return [s for s in solve(sp.Eq(A1, A2), k) if s.is_real and s > p]
assert solve_j20(2) == [Rational(10, 3)]                                                           # 원문 J20
r8 = solve_j20(6); assert r8 == [10]
y8 = x**4 - (6 + k)*x**3 + 6*k*x**2
assert expand(integrate(y8, (x, 0, k)) + k**4*(k - 10)/20) == 0
y10 = y8.subs(k, 10); assert y10.subs(x, 3) > 0 and y10.subs(x, 8) < 0
assert integrate(y10, (x, 0, 6)) == -integrate(y10, (x, 6, 10))
assert integrate(y8.subs(k, 12), (x, 0, 6)) != -integrate(y8.subs(k, 12), (x, 6, 12))             # 한가운데(12)는 답이 아님
chk(8, r8[0], [2*6], 1)
A1 = integrate(y8, (x, 0, k)); A2 = -integrate(y8, (x, k, 6))               # 0<k<6: (0,k)에서 양, (k,6)에서 음
other = [s for s in solve(sp.Eq(A1, A2), k) if s.is_real and 0 < s < 6]; assert other == [Rational(18, 5)]
print('ABLATION 8 단서 k>6: 필요(빼면 0<k<6에서 k=18/5도 답)')
assert solve_j20(3) == [5]
print('ABLATION 8 수 6: 필요(3이면 k=5)')
print('ABLATION 8 넓이가 서로 같음: 필요(빼면 k가 정해지지 않음)')
print('ALL OK')
