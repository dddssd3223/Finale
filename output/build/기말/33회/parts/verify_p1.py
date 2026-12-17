# -*- coding: utf-8 -*-
# p1.py (33회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기 · 소재 글자 · N제 수치와 다름
import os, re
import sympy as sp
from sympy import symbols, diff, integrate, solve, Rational
x, t, a, C = symbols('x t a C', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 5, 3: 2, 4: 1}            # 분담표 ③ ⑤ ② ①
KEY = {1: ('I18', 'I18 후보_순위 1'), 2: ('D11', 'D11 후보_순위 1'), 3: ('I4', 'I4 후보_순위 2'), 4: ('M48', '자체 (가장 가까운 M48)')}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '모든 값', '중근', '실근', '만나', '교점',
                '넓이', '둘러싸인', '역함수', '주기', '|', '절댓값', '접선', '극', '부등식'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                          # 이동 꼴 없음
    assert not re.search(r'\\int_\{?[^}]{0,8}\}?\^\{?x|\\int_x', txt), no                           # 적분으로 정의된 함수 없음
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
# 소재 글자(본문): 정적분 1번, 증가 2번, 부정적분 3번, 수직선 운동 4번 — 이웃끼리 겹치지 않음
full = {n: IT[n]['body'] for n in IT}
assert [n for n in IT if '\\int' in full[n]] == [1]
assert [n for n in IT if '증가' in full[n]] == [2]
assert [n for n in IT if '부정적분' in full[n]] == [3]
assert [n for n in IT if '수직선' in full[n] or '속도' in full[n]] == [4]

def body_nums(no):
    b = re.sub(r'\^\{?-?\d+\}?', '', full[no])              # 지수는 빼고 본문에 쓰인 수
    return {sp.Integer(n) for n in re.findall(r'\d+', b)}

def chk(no, val, wrongs, step):
    ch = [sp.Integer(c_) for c_ in IT[no]['choices']]
    ws = [sp.Integer(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(d) == 1 and dd == step
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and abs(sp.nsimplify(val)) not in body_nums(no))
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 원문 풀이 =====
o1 = integrate(x**2 - x, (x, 0, 1)) + integrate(x + 1, (x, 1, 0)) + integrate(x**2 - 2*x - 1, (x, 1, 3)); assert o1 == -3      # I18 = -3
do = sp.discriminant(diff(x**3 + a*x**2 + (2*a + Rational(7, 3))*x - 5, x), x)
so = sp.solve_univariate_inequality(do <= 0, a, relational=False); assert (so.start, so.end) == (-1, 7)                      # D11 = 9개
assert len([n for n in range(-20, 21) if n in so]) == 9
fo = 4*x**3 - 2*x + C                                                                                                         # I4: f'=12x^2-2
Co = solve((x*fo - 3*x**4 + x**2).subs(x, 1) - 5, C)[0]; assert fo.subs({C: Co, x: -1}) == 3                                   # I4 = 3
p1o, p2o = t**3 - 2*t**2 + 3*t, t**2 + 12*t
to = [r for r in solve(diff(p1o - p2o, t), t) if r >= 0]; assert to == [3] and abs((p1o - p2o).subs(t, 3)) == 27              # M48 = 27
print('원문 풀이 OK (I18=-3, D11=9, I4=3, M48=27)')

# ===== 1번 =====
assert all(s in IT[1]['body'] for s in (r'\int_0^1 (x^2-3x)', r'\int_1^0 (x-1)', r'\int_1^3 (x^2-4x+1)'))
g1, g2, g3 = x**2 - 3*x, x - 1, x**2 - 4*x + 1
val1 = integrate(g1, (x, 0, 1)) + integrate(g2, (x, 1, 0)) + integrate(g3, (x, 1, 3))
assert sp.expand(g1 - g2 - g3) == 0 and val1 == integrate(g3, (x, 0, 3)) == -6                        # 숨은 관계: 합치면 셋째와 같은 함수
w1 = integrate(g1, (x, 0, 1)) + integrate(g2, (x, 0, 1)) + integrate(g3, (x, 1, 3)); assert w1 == -7   # 방향을 바꾸며 부호를 바꾸지 않음
chk(1, val1, [w1], 1)
print('ABLATION 1 세 정적분: 필요(하나라도 빼면 값이 달라짐: %s, %s, %s)' % tuple(val1 - integrate(g, (x, p, q)) for g, p, q in ((g1, 0, 1), (g2, 1, 0), (g3, 1, 3))))

# ===== 2번 =====
assert 'x^3+ax^2+(2a+9)x-5' in IT[2]['body']
f2 = x**3 + a*x**2 + (2*a + 9)*x - 5
D4 = sp.expand(sp.discriminant(diff(f2, x), x)/4); assert sp.expand(D4 - (a + 3)*(a - 9)) == 0
ok2 = [n for n in range(-50, 51) if sp.minimum(diff(f2, x).subs(a, n), x, sp.S.Reals) >= 0]            # 전수: f'>=0인 정수 a
assert ok2 == list(range(-3, 10))
for n in (-3, 9):                                                                                     # 경계: f'이 완전제곱 → 증가
    assert sp.discriminant(diff(f2, x).subs(a, n), x) == 0
val2 = sp.Integer(len(ok2)); assert val2 == 13
w2a = sp.Integer(len([n for n in ok2 if D4.subs(a, n) < 0])); w2b = sp.Integer(9 - (-3)); assert (w2a, w2b) == (11, 12)
chk(2, val2, [w2a, w2b], 1)
print('ABLATION 2 실수 전체의 집합에서 증가: 필요(빼면 a가 정해지지 않음)')
print('ABLATION 2 정수: 필요(빼면 개수가 정해지지 않음)')

# ===== 3번 =====
assert 'xf(x)-3x^4+3x^2' in IT[3]['body'] and 'F(1)=1' in IT[3]['body'] and 'f(-1)' in IT[3]['body']
P3 = -3*x**4 + 3*x**2
fp = sp.cancel(-diff(P3, x)/x); assert fp == 12*x**2 - 6                                              # f = f + x f' + P'  →  f' = -P'/x
f3 = integrate(fp, x) + C
F3 = x*f3 + P3; assert sp.expand(diff(F3, x) - f3) == 0                                               # 모든 C에 대해 F'=f
assert P3.subs(x, 1) == 0                                                                             # F(1)=f(1)
sC = solve(F3.subs(x, 1) - 1, C); assert sC == [3]
val3 = f3.subs({C: 3, x: -1}); assert val3 == 5
# 다항함수 f의 유일성: 일반 5차 이하로 전수
cs = symbols('c0:6'); fg = sum(c_*x**i for i, c_ in enumerate(cs)); Fg = x*fg + P3
sol_g = solve(sp.Poly(sp.expand(diff(Fg, x) - fg), x).all_coeffs() + [Fg.subs(x, 1) - 1], cs, dict=True)
assert len(sol_g) == 1 and sp.expand(fg.subs(sol_g[0]) - f3.subs(C, 3)) == 0
chk(3, val3, [sC[0]], 2)
print('ABLATION 3 F(1)=1: 필요(빼면 적분상수가 정해지지 않음)')
print('ABLATION 3 항등식: 필요(빼면 f를 알 수 없음)')

# ===== 4번 =====
assert 'x_1=t^3-t^2+3t' in IT[4]['body'] and 'x_2=t^2+7t' in IT[4]['body']
p1, p2 = t**3 - t**2 + 3*t, t**2 + 7*t
assert sp.expand(diff(p1 - p2, t) - (3*t + 2)*(t - 2)) == 0
tc = [r for r in solve(diff(p1 - p2, t), t) if r >= 0]; assert tc == [2]                              # 속도가 같아지는 순간은 하나
assert (p1.subs(t, 2), p2.subs(t, 2)) == (10, 18)
val4 = abs((p1 - p2).subs(t, 2)); assert val4 == 8
w4a = p1.subs(t, 2); w4b = diff(p2, t).subs(t, 2); assert (w4a, w4b) == (10, 11) and diff(p1, t).subs(t, 2) == 11
chk(4, val4, [w4a, w4b], 1)
print('ABLATION 4 속도가 같아지는 순간: 필요(빼면 시각이 정해지지 않음)')
print('ABLATION 4 t>=0: 필요(빼면 t=-2/3도 생겨 거리가 둘)')

# ===== 인쇄된 N제·앞 회차와 수치가 다름 =====
ND = '/home/user/Finale/output/N제'
if os.path.isdir(ND):
    import glob
    nj = ''.join(open(f_, encoding='utf-8').read() for f_ in glob.glob(os.path.join(ND, '미적분1_기말_N제_0*.md')))
    def sec(k_):
        return ''.join(m.group(0) for m in re.finditer(r'^## ' + k_ + r'\b.*?(?=^## |\Z)', nj, re.S | re.M))
    for k_, s in (('I18', r'x^2-4x+1'), ('D11', r'(2a+9)x'), ('I4', r'3x^4+3x^2'), ('M48', r't^3-t^2+3t')):
        assert sec(k_) and s not in sec(k_), (k_, s)
    print('N제 대조 OK(같은 키 절에 x^2-4x+1·(2a+9)x·-3x^4+3x^2·t^3-t^2+3t 없음)')
PD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import glob as _g
prev = ''.join(open(f_, encoding='utf-8').read() for f_ in _g.glob(os.path.join(PD, '*회', 'parts', '*.py')) if os.sep + '33회' + os.sep not in f_)
for s in (r'(x^2-4x+1)\,dx', r'ax^2+(2a+9)x', r'3x^4+3x^2', r't^3-t^2+3t'):
    assert s not in prev, s
print('앞 회차 대조 OK')
print('ALL OK')
