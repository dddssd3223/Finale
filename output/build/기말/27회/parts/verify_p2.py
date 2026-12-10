# -*- coding: utf-8 -*-
# p2.py (27회 5–8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성(전수) · 선지 등차 · wrongs 실제 경로 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, factor, sqrt
x, t, k, a, b, c = symbols('x t k a b c', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {5: 5, 6: 2, 7: 1, 8: 3}            # 분담표 ⑤ ② ① ③
KEY = {5: ('I29', 'I29 후보_순위 3'), 6: ('D36', 'D36 후보_순위 4'), 7: ('D42', 'D42 v3_추가 1'), 8: ('D10', 'D10 결합 1')}
DIFF = {5: -1, 6: 5, 7: 1, 8: 1}
assert sorted(IT) == [5, 6, 7, 8]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '중'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'class="fig"' not in it['body']
    txt = it['body'] + ' '.join(v for _, v in it.get('cond', []))
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '개수', '중근', '넓이', '실근', '만나', '교점',
                '부정적분', '|f(', '역함수', '부등식', '주기', '접선', '접하', '접할'):
        assert bad not in txt, (no, bad)
    if no != 6: assert '증가' not in txt and '감소' not in txt, no
    assert not re.search(r'[a-z]\(x\s*[-+]\s*[0-9a-z]\)', txt), no                 # 이동 꼴 없음
    assert not re.search(r'\(x-[a-z]\)\^2', txt), no
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5

def num(s): return sp.Integer(s.strip())

def body_nums(no):
    s = re.sub(r'\^\d+', '', IT[no]['body'] + ' '.join(v for _, v in IT[no].get('cond', [])))
    s = re.sub(r'x_\d', '', s)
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
for fo in (Rational(15, 2) * x**3 + 0 * x, 9 * x, Rational(35, 2) * x**5):           # 기함수, ∫0^1 xf = 3
    fo = fo * 3 / integrate(x * fo, (x, 0, 1))
    assert integrate((x + 2)**2 * fo, (x, -1, 1)) == 24                                 # I29 = 24
F36 = Rational(1, 4) * x**4 - 2 * x**3 + a * x**2                                        # b=0
Q36 = expand(diff(F36, x) / x); a36 = solve(Q36.subs(x, 3), a)[0]; assert a36 == Rational(9, 2)
assert diff(F36, x).subs(x, 1).subs(a, a36) == 4                                         # D36 = 4
f42 = x**4 - 8 * x**3 + 22 * x**2 - 24 * x + 9
assert expand(f42 - (x - 1)**2 * (x - 3)**2) == 0                                        # D42: f=(x-1)^2(x-3)^2, ㄱㄴㄷ
assert expand(diff(f42, x) - (4 * (x - 1) * (x - 2) * (x - 3))) == 0
assert expand(f42 - diff(f42, x) * (x - 3) - (-(x - 3)**2 * (x - 1) * (3 * x - 7))) == 0        # ㄷ: a>3이면 음수 → 참
F10 = -x**3 + a * x**2
assert solve(Rational(2, 3) * a + 3, a) == [Rational(-9, 2)] and F10.subs(x, -2).subs(a, Rational(-9, 2)) == -10   # D10 = -10
print('원문 풀이 OK (I29=24, D36=4, D42=ㄱㄴㄷ, D10=-10)')

# ===== 5번 =====
vals5 = set()
for fo in (x, x**3, x**5 + x, 3 * x**3 - x):
    fo = fo * 2 / integrate(x * fo, (x, 0, 2))                                          # ∫0^2 xf = 2
    sol = solve(integrate((x + k)**2 * fo, (x, -2, 2)) - 24, k)
    assert len(sol) == 1; vals5.add(sol[0])
assert vals5 == {3}                                                                      # f에 무관, 유일
val5 = 3
w5 = solve(2 * k * 2 - 24, k)[0]; assert w5 == 6                                         # 2배 누락
chk(5, val5, [w5])
print('ABLATION 5 f(-x)=-f(x): 필요(빼면 예 f=x^2+... 에서 k가 달라짐)')
fe = x + x**2; fe = fe * 2 / integrate(x * fe, (x, 0, 2))
assert solve(integrate((x + k)**2 * fe, (x, -2, 2)) - 24, k) != [3]
print('ABLATION 5 ∫0^2 xf=2: 필요(빼면 k가 정해지지 않음)')

# ===== 6번 =====
f6 = Rational(1, 2) * x**4 - Rational(4, 3) * x**3 + a / 2 * x**2 + b * x
fp6 = diff(f6, x)
assert fp6.subs(x, 0) == b
def ok6(av, bv, lo=0, hi=2, N=400):
    g = fp6.subs({a: av, b: bv})
    # (가) x=0 극값: g(0)=0이고 좌우 부호 변화
    if g.subs(x, 0) != 0: return False
    e = Rational(1, 10**4)
    if not (g.subs(x, -e) * g.subs(x, e) < 0): return False
    # (나) (0,2)에서 증가: g>=0 (같은 0은 고립점)
    return all(g.subs(x, lo + (hi - lo) * Rational(i, N)) >= 0 for i in range(1, N))
assert ok6(2, 0) and not ok6(Rational(199, 100), 0) and not ok6(2, Rational(1, 100))
# 조건을 만족하는 a의 집합 = [2, ∞), b=0 (격자 전수)
grid = [Rational(i, 4) for i in range(-8, 41)]
A6 = [av for av in grid if ok6(av, 0)]; assert min(A6) == 2 and all(av >= 2 for av in A6) and all(ok6(av, 0) for av in grid if av >= 2)
T6 = expand(fp6.subs(b, 0).subs(x, a)); assert expand(T6 - (a**2 * (2 * a - 3))) == 0
assert all(diff(T6, a).subs(a, 2 + Rational(i, 10)) > 0 for i in range(0, 200))
val6 = T6.subs(a, 2); assert val6 == 4
# 오답: 끝값만 확인 → a>=0, 그 범위에서 T6 최솟값
Q6 = 2 * x**2 - 4 * x + a
assert solve(Q6.subs(x, 0), a) == [0] and solve(Q6.subs(x, 2), a) == [0]
cr = [r for r in solve(diff(T6, a), a) if r > 0]; assert cr == [1]
w6 = min(T6.subs(a, 0), T6.subs(a, 1)); assert w6 == -1
chk(6, val6, [w6])
def ok6n(av, bv, N=200):
    g = fp6.subs({a: av, b: bv})
    return all(g.subs(x, 2 * Rational(i, N)) >= 0 for i in range(1, N))
cand = [(av, bv) for av in [Rational(i, 4) for i in range(-8, 17)] for bv in [Rational(i, 4) for i in range(0, 9)] if ok6n(av, bv)]
alt = min(fp6.subs({a: av, b: bv}).subs(x, av) for av, bv in cand)
assert alt < 4
print(f'ABLATION 6 (가): 필요(빼면 b>0이 허용되어 f\'(a)가 {alt}까지 작아짐)')
assert sp.limit(T6, a, -sp.oo) == -sp.oo
print('ABLATION 6 (나): 필요(빼면 a에 아래 한계가 없어 최솟값이 없음)')

# ===== 7번 =====
gp = x**4 - 8 * x**3 + 22 * x**2 - 24 * x - k
h = (x - 1)**2 * (x - 3)**2
assert expand(gp - (h - (k + 9))) == 0
def no_ext(kv):
    g = sp.Poly(gp.subs(k, kv), x)
    roots = [r for r in sp.real_roots(g)]
    # 부호가 바뀌는 근(홀수 중복도)이 없어야 함
    from collections import Counter
    cnt = Counter(roots)
    return all(m % 2 == 0 for m in cnt.values())
K7 = [kv for kv in range(-15, 5) if no_ext(kv)]
assert K7 == list(range(-15, -8))                                                        # 정수 전수: k<=-9
assert no_ext(-9) and not no_ext(Rational(-89, 10)) and not no_ext(-8)
val7 = max(K7); assert val7 == -9
assert expand(gp.subs(k, -8) - ((x - 2)**2 * (x**2 - 4 * x + 2))) == 0                         # 오답 경로: 극댓값 높이
w7 = -8
chk(7, val7, [w7])
print('ABLATION 7 극값을 갖지 않도록: 필요(극값을 갖도록 하면 최댓값이 없음)')

# ===== 8번 =====
g8 = integrate(-3 * t**2 + 2 * a * t + b, (t, 0, x)); assert expand(g8 - (-x**3 + a * x**2 + b * x)) == 0
gp8 = diff(g8, x)
def ok8(av, bv, use_ga=True, use_na=True):
    # g'은 위로 볼록한 이차식이라 정확한 판정: (가) [-2,0]에서 g'>=0 ⇔ 양 끝값 >= 0, (나) (0,∞)에서 g'<=0 ⇔ g'(0)<=0 이고 (꼭짓점 a/3<=0 또는 꼭짓점 값<=0)
    g = gp8.subs({a: av, b: bv})
    if use_ga and not (g.subs(x, -2) >= 0 and g.subs(x, 0) >= 0): return False
    v = Rational(av, 3) if av.is_Rational else av / 3
    if use_na and not (g.subs(x, 0) <= 0 and (v <= 0 or g.subs(x, v) <= 0)): return False
    return True
grid = [Rational(i, 2) for i in range(-16, 9)]
S = [(av, bv) for av in grid for bv in grid if ok8(av, bv)]
assert all(bv == 0 and av <= -3 for av, bv in S) and (-3, 0) in S
vals8 = {g8.subs({a: av, b: bv, x: 1}) for av, bv in S}
val8 = max(vals8); assert val8 == -4 and (-3, 0) in S
w8a = -3                                                                                  # a 값
chk(8, val8, [w8a])
# 빼 보기
Sa = [(av, bv) for av in grid for bv in grid if ok8(av, bv, use_ga=False)]
assert max(g8.subs({a: av, b: bv, x: 1}) for av, bv in Sa) > -4
print('ABLATION 8 (가): 필요(빼면 a=0, b=0도 되어 g(1)의 최댓값이 -1)')
Sn = [(av, bv) for av in grid for bv in grid if ok8(av, bv, use_na=False)]
assert max(g8.subs({a: av, b: bv, x: 1}) for av, bv in Sn) > -4
print('ABLATION 8 (나): 필요(빼면 b>0이 허용되어 g(1)=-1+a+b가 위로 끝없음 — 격자 안에서도 -4보다 큼)')
print('ALL OK')
