# -*- coding: utf-8 -*-
# p2.py (34회 5–8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성(후보 전수) · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand
x, t, a, C = symbols('x t a C', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {5: 4, 6: 3, 7: 5, 8: 2}            # 분담표 ④ ③ ⑤ ②
KEY = {5: ('I22', 'I22 후보_순위 1'), 6: ('D20', 'D20 후보_순위 1'), 7: ('M38', 'M38 후보_순위 1'), 8: ('M12', 'M12 후보_순위 1')}
assert sorted(IT) == [5, 6, 7, 8]
def text(n): return IT[n]['body'] + ''.join(v for _, v in IT[n].get('cond', [])) + IT[n].get('after', '')
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐') and it['precedent'] and it['level'] in ('하', '중')
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = text(no)
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '그림', '모든 값', '값의 합', '중근', '주기', '|', '접선', '넓이', '부등식'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgFh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                         # 이동 꼴 없음
    # 18번 장치(점대칭으로 이어 붙인 함수, lim h/(g(x+h)-g(x)))·17번 장치(절댓값 미분가능성, 합성 방정식) 없음
    for bad in ('\\lim', '\\begin{cases}', 'f(f(', '미분가능', '2f('):
        assert bad not in txt, (no, bad)
    for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'] + it['wrong'], re.S):
        assert '<' not in mm and '>' not in mm, mm
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
# 소재 배치: 수직선 운동 7번 하나, 실근 8번 하나, 정적분 기호 5번 하나
assert [n for n in IT if '수직선' in text(n)] == [7] and [n for n in IT if '실근' in text(n)] == [8]
assert [n for n in IT if '\\int' in text(n)] == [5] and [n for n in IT if '거리' in text(n)] == [7]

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

# ===== 5번 (I22) =====
def solve_i22(p1, p2, c, at):                      # 최고차항 계수 1 삼차, x=p1, p2에서 극값, ∫_{-c}^{c} f = 0 → f(at) (후보 전수)
    f = integrate(expand(3*(x - p1)*(x - p2)), x) + C
    s = solve(integrate(f, (x, -c, c)), C); assert len(s) == 1
    return s[0], f.subs(C, s[0]).subs(x, at)
assert solve_i22(-1, 2, 2, 4) == (2, 18)                                                            # 원문 I22
C5, val5 = solve_i22(-1, 3, 2, 5); assert (C5, val5) == (4, 9)
f5 = x**3 - 3*x**2 - 9*x + 4
assert expand(diff(f5, x) - 3*(x + 1)*(x - 3)) == 0 and integrate(f5, (x, -2, 2)) == 0
assert diff(f5, x, 2).subs(x, -1) < 0 < diff(f5, x, 2).subs(x, 3)                                    # 두 점에서 실제로 극값
assert expand(integrate(x**3 - 3*x**2 - 9*x + C, (x, -2, 2)) - 2*(-8 + 2*C)) == 0
w5 = (x**3 - 3*x**2 - 9*x + solve(-8 + 4*C, C)[0]).subs(x, 5); assert w5 == 7                        # 이차항 정적분의 2배 빠뜨림
chk(5, val5, [w5], 1)
assert sp.simplify((x**3 - 3*x**2 - 9*x + C).subs(x, 5) - (5 + C)) == 0
print('ABLATION 5 정적분 조건: 필요(빼면 f(5)=5+C로 정해지지 않음)')
assert solve_i22(-1, 2, 2, 5)[1] != 9 and solve_i22(-1, 3, 1, 5)[1] != 9
print('ABLATION 5 극값을 갖는 점 x=3: 필요(원문처럼 2이면 f(5)가 달라짐)')
print('ABLATION 5 적분 구간: 필요(-1에서 1까지이면 C=1이라 f(5)=6)')

# ===== 6번 (D20) =====
def solve_d20(c0, M):                              # f = 2x^3-3(2a+1)x^2+6a(a+1)x+c0, 극댓값 M → (a, 극솟값) 후보 전수
    f = 2*x**3 - 3*(2*a + 1)*x**2 + 6*a*(a + 1)*x + c0
    assert expand(diff(f, x) - 6*(x - a)*(x - a - 1)) == 0                 # a < a+1, 최고차항 양수: x=a 극대, x=a+1 극소
    out = []
    for s in sp.real_roots(sp.Poly(expand(f.subs(x, a) - M), a)):
        out.append((s, sp.simplify(f.subs(x, a + 1).subs(a, s))))
    return sorted(set(out))
assert solve_d20(8, 4) == [(-2, 3)]                                                                 # 원문 D20
r6 = solve_d20(3, 8); assert r6 == [(1, 7)]
f6 = 2*x**3 - 9*x**2 + 12*x + 3
assert f6.subs(x, 1) == 8 and f6.subs(x, 2) == 7 and expand(diff(f6, x) - 6*(x - 1)*(x - 2)) == 0
assert expand((2*x**3 - 3*(2*a + 1)*x**2 + 6*a*(a + 1)*x + 3).subs(x, a) - (2*a**3 + 3*a**2 + 3)) == 0
assert expand(2*a**3 + 3*a**2 - 5 - (a - 1)*(2*a**2 + 5*a + 5)) == 0 and sp.discriminant(2*a**2 + 5*a + 5, a) < 0
chk(6, r6[0][1], [8 + 1], 1)
print('ABLATION 6 극댓값 8: 필요(빼면 a가 정해지지 않음)')
assert solve_d20(8, 8) != r6 and solve_d20(3, 4) != r6
print('ABLATION 6 상수항 3: 필요(8이면 a와 극솟값이 달라짐)')

# ===== 7번 (M38) =====
def solve_m38(x1, x2, dist, ask=None):             # 거리가 dist인 시각 전수(t>=0) → [(t, 묻는 값)]
    D = expand(x1 - x2); out = []
    ask = diff(x1, t) + diff(x2, t) if ask is None else ask
    for sg in (1, -1):
        for r in sp.real_roots(sp.Poly(D - sg*dist, t)):
            if r >= 0: out.append((r, ask.subs(t, r)))
    return sorted(set(out))
assert solve_m38(t**3 + 2*t**2 - 3*t, t**2 + 5*t, 12) == [(3, 47)]                                 # 원문 M38 (p+q)
x1, x2 = t**3 + 4*t**2 + t, t**2 + 10*t
v1 = diff(x1, t); assert expand(v1 - (3*t**2 + 8*t + 1)) == 0
r7 = solve_m38(x1, x2, 27, v1); assert r7 == [(3, 52)]
h7 = expand(x1 - x2); assert h7 == t**3 + 3*t**2 - 9*t
assert expand(diff(h7, t) - 3*(t + 3)*(t - 1)) == 0 and h7.subs(t, 1) == -5
assert sp.minimum(h7, t, sp.Interval(0, sp.oo)) == -5                                                # 차가 -27이 되는 시각 없음
assert expand(h7 - 27 - (t - 3)*(t + 3)**2) == 0
assert '+q' not in text(7) and '합' not in text(7)                                                    # 묻는 값은 하나
chk(7, r7[0][1], [(3*t**2 + 8*t).subs(t, 3)], 1)
assert len(solve_m38(x1, x2, 5, v1)) == 2 and all(v != 52 for _, v in solve_m38(x1, x2, 5, v1))
print('ABLATION 7 거리 27: 필요(5이면 그 순간이 두 번이고 값도 다름)')
assert solve_m38(t**3 + 4*t**2 + 3*t, x2, 27, diff(t**3 + 4*t**2 + 3*t, t)) != r7
print('ABLATION 7 위치식의 일차항: 필요(x1의 일차항이 3t이면 시각과 속도가 달라짐)')

# ===== 8번 (M12) =====
def solve_m12(lhs, rhs0, rng=range(-200, 200)):   # lhs = rhs0 + a: 서로 다른 세 실근, 곱 양수인 정수 a 전수
    ok = []
    for av in rng:
        rs = sp.real_roots(sp.Poly(expand(lhs - rhs0 - av), x))
        if len(set(rs)) == 3 and len(rs) == 3 and sp.N(sp.Mul(*rs)) > 0 and sp.Mul(*rs) != 0: ok.append(av)
    return ok
o = solve_m12(x**3 + 4*x**2 - 9*x - 14, x**2); assert (o[0], o[-1], max(o) + min(o)) == (-13, 12, -1)    # 원문 M12
lhs8 = x**3 + x**2 - 12*x - 10
ok8 = solve_m12(lhs8, x**2); assert ok8 == list(range(-9, 6)) and len(ok8) == 15
h8 = expand(lhs8 - x**2); assert h8 == x**3 - 12*x - 10 and expand(diff(h8, x) - 3*(x + 2)*(x - 2)) == 0
assert (h8.subs(x, -2), h8.subs(x, 2)) == (6, -26)
assert sp.Poly(h8 - a, x).all_coeffs()[-1] == -10 - a                                               # 세 근의 곱 = 10 + a
chk(8, len(ok8), [len(ok8) + 1], 1)
three = [av for av in range(-200, 200) if len(set(sp.real_roots(sp.Poly(h8 - av, x)))) == 3]
assert three == list(range(-25, 6)) and len(three) == 31
print('ABLATION 8 세 실근의 곱이 양수: 필요(빼면 -26<a<6이라 31개)')
print('ABLATION 8 서로 다른 세 실근: 필요(빼면 세 실근의 곱을 말할 수 없고 a의 범위가 위로 끝이 없음)')
assert len(solve_m12(x**3 + x**2 - 3*x - 10, x**2)) == 1
print('ABLATION 8 일차항의 계수 -12: 필요(-3이면 극값이 -8, -12라 1개)')
print('ALL OK')
