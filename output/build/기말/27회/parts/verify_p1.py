# -*- coding: utf-8 -*-
# p1.py (27회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, factor, Piecewise
x, t, k, a = symbols('x t k a', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 2, 3: 4, 4: 5}   # 2번 ①→②(회차 정답 분포, 진행자)            # 분담표 ③ ① ④ ②
KEY = {1: ('I20', 'I20 후보_순위 4'), 2: ('J53', 'J53 후보_순위 4'), 3: ('I54', 'I54 후보_순위 2'), 4: ('D59', 'D59 후보_순위 2')}
DIFF = {1: 2, 2: 1, 3: 1, 4: -1}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '개수', '중근', '넓이', '실근', '만나', '교점',
                '부정적분', '|f(', '역함수', '부등식', '증가', '감소', '주기'):
        assert bad not in txt, (no, bad)
    if no != 4: assert '접' not in txt, no                                      # 접선·접하 는 4번만
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
assert sum('수직선' in IT[n]['body'] for n in IT) == 1 and '수직선' in IT[2]['body']
# 이동 꼴: 1번만 f(x+2)
for n in (2, 3, 4):
    assert not re.search(r'[a-z]\(x\s*[-+]\s*[0-9a-z]', IT[n]['body']), n

def num(s): return sp.Integer(s.strip())

def body_nums(no):
    s = re.sub(r'\^\d+', '', IT[no]['body'])
    return {sp.Integer(n) for n in re.findall(r'\d+', s)}

def chk(no, val, wrongs):
    ch = [num(s) for s in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(d) == 1 and dd == DIFF[no]
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and abs(sp.nsimplify(val)) not in body_nums(no))
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 원문 풀이 =====
# I20: 예 f = 3 + 2cos(pi x)는 다항식이 아니므로, 우함수·주기 2인 연속함수를 [-1,1]에서 3x^2+c로 두고 주기 연장
def per_int(g, A, B, P=2):   # g: [-1,1]에서의 식(우함수), 주기 2로 연장한 함수의 [A,B] 적분
    A, B = sp.nsimplify(A), sp.nsimplify(B)
    tot = 0; n = sp.floor((A + 1) / P)
    while True:
        lo, hi = -1 + n * P, 1 + n * P
        if lo >= B: break
        s, e = max(lo, A), min(hi, B)
        if s < e: tot += integrate(g.subs(x, x - n * P), (x, s, e))
        n += 1
    return sp.simplify(tot)
gs = [g * 6 / integrate(g, (x, -1, 1)) for g in [3 * x**2 + 1, 5 - 6 * x**2 + 3, 1 + 0 * x, x**4 + 2]]
for g in gs:
    assert per_int(g, -1, 3) == 12 and per_int(g, 0, 15) == 45                   # I20 = 45 (f에 무관)
x0 = t**3 - 2 * t**2 + k * t
kk = solve(x0.subs(t, 1) + 3, k); assert kk == [-2]
assert (x0.subs(k, -2).subs(t, 3) - x0.subs(k, -2).subs(t, 1)) == 6               # J53 = 6
assert solve(integrate(4 * x**3 + a, (x, 0, 1)) - 8, a) == [7]                     # I54 = 7
f59 = x**3 + 3 * a * x**2 - 9 * a**2 * x + 4
A59 = [r for r in solve(f59.subs(x, -3 * a) - 5, a) if r.is_real and r > 0]; assert A59 == [Rational(1, 3)]
assert all(not (r.is_real and r > 0) for r in solve(f59.subs(x, a) - 5, a))
assert f59.subs(a, Rational(1, 3)).subs(x, 2) == 14                                # D59 = 14
print('원문 풀이 OK (I20=45, J53=6, I54=7, D59=14)')

# ===== 1번 =====
gs1 = [g * 8 / integrate(g, (x, -1, 1)) for g in [3 * x**2 + 1, 9 - 6 * x**2, 1 + 0 * x, x**4 + 2, 4 * x**2]]
vals = {per_int(g, 0, 9) for g in gs1}; assert vals == {36}                          # 여러 f에서 같은 값 = 정해짐
val1 = vals.pop()
w1a = 4 * 8; w1b = 4 * 8 + 8; assert (w1a, w1b) == (32, 40)
chk(1, val1, [w1a, w1b])
# 빼 보기: 우함수 조건을 빼면 [0,1] 적분이 정해지지 않음
h1, h2 = 1 + x + 0 * x**2, 1 - x                                                   # 우함수 아님, [-1,1] 적분 2
h1, h2 = [h * 4 for h in (h1, h2)]
assert integrate(h1, (x, -1, 1)) == 8 == integrate(h2, (x, -1, 1)) and integrate(h1, (x, 0, 1)) != integrate(h2, (x, 0, 1))
print('ABLATION 1 f(-x)=f(x): 필요(빼면 [8,9] 부분이 정해지지 않음)')
print('ABLATION 1 f(x+2)=f(x): 필요(빼면 [1,9]의 적분이 정해지지 않음)')

# ===== 2번 =====
v = 3 * t**2 - 2 * t - 5
assert factor(v) == (t + 1) * (3 * t - 5)
dx = integrate(v, (t, 1, 3)); assert dx == 8
val2 = -2 + dx; assert val2 == 6
chk(2, val2, [dx])
print('ABLATION 2 x(1)=-2: 필요(빼면 적분상수가 정해지지 않음)')

# ===== 3번 =====
sol3 = solve(integrate(4 * x**3 + a, (x, 1, 2)) - 20, a); assert sol3 == [5]
w3 = solve(16 + a - 20, a)[0]; assert w3 == 4                                      # 아래끝 값 누락
chk(3, sol3[0], [w3])
print('ABLATION 3 아래끝 1: 필요(아래끝 0이면 16+2a=20, a=2)')
assert solve(integrate(4 * x**3 + a, (x, 0, 2)) - 20, a) == [2]

# ===== 4번 =====
f4 = x**3 + 3 * a * x**2 - 9 * a**2 * x + 11
assert expand(diff(f4, x) - 3 * (x - a) * (x + 3 * a)) == 0
# y=6이 접함 ⇔ f(x)-6이 (x-r)^2 인수 ⇔ 판별식 0 → 양수 a 전수
disc = sp.discriminant(f4 - 6, x)
A4 = sorted({r for r in solve(disc, a) if r.is_real and r > 0}); assert A4 == [1]
assert all(not (r.is_real and r > 0) for r in solve(f4.subs(x, -3 * a) - 6, a))      # 극대 쪽은 양수 a 없음
val4 = f4.subs(a, 1).subs(x, 2); assert val4 == 13
w4 = 14                                                                            # 원문 답
chk(4, val4, [w4])
print('ABLATION 4 양수 a: 필요(빼면 a<0에서 극대가 x=a, 11-5a^3=6은 a=1뿐이지만 x=-3a 극소 쪽 27a^3+11=6의 실근 a=-(5/27)^(1/3)도 생김)')
neg = [r for r in solve(f4.subs(x, -3 * a) - 6, a) if r.is_real]; assert len(neg) == 1 and neg[0] < 0
assert f4.subs(a, neg[0]).subs(x, 2) != 13
print('ABLATION 4 직선 y=6: 필요(높이를 바꾸면 a가 바뀜)')
print('ALL OK')
