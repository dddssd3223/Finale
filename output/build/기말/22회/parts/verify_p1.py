# -*- coding: utf-8 -*-
# p1.py (22회 1–4번, 재출제판) 검증: 원문·뼈대 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기 · Opus판과 다름
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, nsimplify, Abs
x, t, a, k = symbols('x t a k', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
def load(p):
    ns = {}
    with open(p, encoding='utf-8') as fh:
        exec(fh.read(), ns)
    return ns['ITEMS']
IT = load(os.path.join(HERE, 'p1.py'))
OLD = load(os.path.join(HERE, '..', 'parts_opus', 'p1.py'))
WANT = {1: 2, 2: 4, 3: 1, 4: 3}            # 분담표 ② ④ ① ③ 그대로
KEY = {1: ('I55', 'I55 후보_순위 2'), 2: ('M41', 'M41 후보_순위 4'), 3: ('J31', 'J31 학교식_예상 2'), 4: ('I27', '자체 (가장 가까운 I27)')}
STEP = {1: 2, 2: 1, 3: 1, 4: 1}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert '함정 추가' not in it['vtype']
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    assert '이러한' not in txt and '이와 같은' not in txt and 'ㄱ' not in txt and '오직 하나' not in txt and '합은' not in txt and '속한' not in txt
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
    # Opus판과 본문·선지·정답 값이 다름
    assert it['body'] != OLD[no]['body'] and it['choices'] != OLD[no]['choices']
    assert it['choices'][it['ans'] - 1] != OLD[no]['choices'][OLD[no]['ans'] - 1], no
assert not any('넓이' in IT[n]['body'] for n in IT)                                                  # 같은 쪽 넓이 없음
assert sum('수직선' in IT[n]['body'] for n in IT) == 1 and '수직선' in IT[3]['body']                  # 수직선 운동은 3번 하나
assert not any('|f' in IT[n]['body'] for n in IT)                                                    # |f| 장치 없음
print('Opus판과 다름 OK (본문·선지·정답 값)')

def num(c): return sp.Integer(c.strip())

def chk(no, val, wrongs):
    ch = [num(c) for c in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    body_nums = {sp.Integer(n) for n in re.findall(r'\d+', IT[no]['body'])}
    good = (IT[no]['ans'] == WANT[no] and nsimplify(val) == ch[IT[no]['ans'] - 1] and len(set(ch)) == 5 and len(d) == 1
            and dd == STEP[no] and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w in ch and w != nsimplify(val) for w in ws)
            and abs(nsimplify(val)) not in body_nums)
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

def extrema(f, lo, hi):
    pts = [lo, hi] + [r for r in solve(diff(f, x), x) if r.is_real and lo < r < hi]
    v = [f.subs(x, p) for p in pts]
    return sp.Max(*v), sp.Min(*v)

# ===== 원문·뼈대 풀이 =====
assert integrate(x + Abs(x - 3), (x, 1, 4)) == 10                                                   # I55 원문 10
assert integrate(x + Abs(x - 1), (x, 0, 4)) == 13                                                   # 학교식_예상 1: 13
fM = x**3 - 3*x**2 + a
M0, m0 = extrema(fM, 1, 4); assert solve(M0 + m0 - 20, a) == [4]                                     # M41 원문 a=4
for aa, want in ((0, 16), (-12, 16)):                                                                # v3_추가 1: a=0, -12에서 k 최솟값 16
    Mv, mv = extrema(fM.subs(a, aa), 1, 4); assert sp.Max(Mv, -mv) == want
v0 = -3*t**2 + 3*t + 6
assert [r for r in solve(v0, t) if r > 0] == [2] and integrate(v0, (t, 0, 2)) == 10                 # J31 원문 10
D0 = integrate(-3*t**2 + 4*t + 15, (t, 0, t)); assert sp.factor(D0) == sp.factor(-t*(t - 5)*(t + 3)) and D0.subs(t, 3) == 36   # 학교식_예상 2: 36
assert solve(2*(a**3 - 7*a) + 12, a) == [-3, 1, 2]                                                   # I27 원문 근 1, 2, -3 → 합 3
print('원문·뼈대 풀이 OK (I55=10, 학교식1=13, M41 a=4, v3_추가1 k=16, J31=10, 학교식2=36, I27=3)')

# ===== 1번 =====
g1 = x**2 - Abs(2*x - 4)
val1 = integrate(g1, (x, 1, 4)); assert val1 == 16
p1a, p1b = integrate(x**2 + 2*x - 4, (x, 1, 2)), integrate(x**2 - 2*x + 4, (x, 2, 4))
assert (p1a, p1b) == (Rational(4, 3), Rational(44, 3)) and p1a + p1b == 16                          # 해설 그대로
assert integrate(x**2, (x, 1, 4)) == 21 and integrate(Abs(2*x - 4), (x, 1, 4)) == 5                 # 빠른 풀이
w1 = integrate(x**2 - (2*x - 4), (x, 1, 4)); assert w1 == 18                                         # |2x-4|=2x-4로 전 구간
chk(1, val1, [w1])
assert integrate(-Abs(2*x - 4), (x, 1, 4)) != val1
print('ABLATION 1 이차항 x^2: 필요(빼면 -5)')
assert integrate(x**2 - (2*x - 4), (x, 1, 4)) != val1
print('ABLATION 1 절댓값: 필요(빼면 18)')
assert integrate(g1, (x, 2, 4)) != val1
print('ABLATION 1 아래끝 1: 필요(꺾이는 점 왼쪽 조각이 사라지면 값 바뀜)')

# ===== 2번 =====
f2 = -x**3 + 3*x + 7
assert sorted(solve(diff(f2, x), x)) == [-1, 1]                                                      # -1은 구간 밖, 1은 안
assert (f2.subs(x, 0), f2.subs(x, 1), f2.subs(x, 3)) == (7, 9, -11)
M2, m2 = extrema(f2, 0, 3); assert (M2, m2) == (9, -11)
# k의 최솟값: 모든 x in [0,3]에서 -k<=f<=k  ⇔  k>=max(M, -m). 촘촘한 격자로도 확인
val2 = sp.Max(M2, -m2); assert val2 == 11
grid = [Rational(i, 1000) for i in range(0, 3001)]
assert max(abs(f2.subs(x, g)) for g in grid[::7] + [Rational(3), Rational(1)]) == 11
w2 = f2.subs(x, 1); assert w2 == 9 and w2 == M2                                                      # 극댓값(=최댓값)만 보고 끝값 f(3)과 비교하지 않음
assert f2.subs(x, 0) not in [num(c) for c in IT[2]['choices']]                                       # f(0)=7은 선지 밖
chk(2, val2, [w2])
Mb, mb = extrema(f2, 0, 2); assert sp.Max(Mb, -mb) != val2
print('ABLATION 2 구간 끝 3: 필요(2이면 최솟값이 5가 되어 k의 최솟값 9)')
Mc, mc = extrema(-x**3 + 3*x, 0, 3); assert sp.Max(Mc, -mc) != val2
print('ABLATION 2 상수항 7: 필요(빼면 18)')
assert M2 != val2
print('ABLATION 2 왼쪽 부등식 -k<=f: 필요(빼면 f<=k만 남아 k의 최솟값 9)')
assert -m2 == val2
print('ABLATION 2 오른쪽 부등식 f<=k: k>=9로 걸리지만 왼쪽이 더 세어 값은 그대로(이중부등식 한 묶음이 뼈대 v3_추가 1의 꼴)')

# ===== 3번 =====
v3 = 6*t**2 - 18*t + 12
assert sp.factor(v3) == sp.factor(6*(t - 1)*(t - 2))
rt = sorted(solve(v3, t)); assert rt == [1, 2] and all(r > 0 for r in rt)                           # 속도가 같은 시각 a=1, b=2 (둘 다 양수, 버릴 근 없음)
D3 = integrate(v3, (t, 0, t)); assert expand(D3 - (2*t**3 - 9*t**2 + 12*t)) == 0
assert sp.Poly(2*t**2 - 9*t + 12, t).discriminant() < 0                                              # t>0에서 위치 차가 항상 양수(거리 = 위치 차)
val3 = Abs(D3.subs(t, 2)); assert val3 == 4
w3 = Abs(D3.subs(t, 1)); assert w3 == 5                                                              # 앞선 시각 t=a에서의 거리
w3b = Abs(integrate(v3, (t, 1, 2))); assert w3b == 1 and w3b not in [num(c) for c in IT[3]['choices']]   # 두 근 사이 적분 값 1은 선지 밖
chk(3, val3, [w3])
print('ABLATION 3 a<b(늦은 시각 b): 필요(t=a이면 5)')
D3b = integrate(6*t**2 - 18*t, (t, 0, t)); assert Abs(D3b.subs(t, 3)) != val3
print('ABLATION 3 상수항 12: 필요(빼면 속도가 같은 시각이 t=3 하나, 거리 27)')
print('ABLATION 3 동시에 원점 출발: 필요(출발 위치가 다르면 위치 차에 상수가 더해져 값 바뀜)')

# ===== 4번 =====
g4 = a*x**3 + 3*a*x**2 - 9*x - 12
I4 = expand(integrate(g4, (x, -2, 2))); assert I4 == 16*a - 48
s4 = solve(I4 - 32, a); assert s4 == [5]                                                             # 일차식이라 a는 하나
val4 = s4[0]
assert expand(2*integrate(3*a*x**2 - 12, (x, 0, 2)) - I4) == 0                                       # 해설: 짝수차 항만 남김
w4 = solve(integrate(3*a*x**2 - 12, (x, 0, 2)) - 32, a); assert w4 == [7]                            # 2배 누락
w4b = solve(2*integrate(3*a*x**2, (x, 0, 2)) - 32, a); assert w4b == [2]                             # 상수항까지 지움 → 선지 밖
assert w4b[0] not in [num(c) for c in IT[4]['choices']]
chk(4, val4, w4)
assert solve(expand(integrate(g4, (x, -1, 1))) - 32, a) != [5]
print('ABLATION 4 구간 [-2, 2]: 필요([-1, 1]이면 a=28)')
assert solve(expand(integrate(a*x**3 + 3*a*x**2 - 9*x, (x, -2, 2))) - 32, a) != [5]
print('ABLATION 4 상수항 -12: 필요(빼면 a=2)')
assert solve(I4 - 16, a) != [5]
print('ABLATION 4 등식의 값 32: 필요(값이 바뀌면 a가 바뀜)')
print('ALL OK')
