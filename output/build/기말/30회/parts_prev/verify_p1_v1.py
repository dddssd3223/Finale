# -*- coding: utf-8 -*-
# p1.py (30회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기 · 소재 글자
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, factor
x, t, a, k, c, C = symbols('x t a k c C', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 5, 3: 1, 4: 4}            # 분담표 ③ ⑤ ① ④
KEY = {1: ('I51', 'I51 후보_순위 4'), 2: ('M18', 'M18 후보_순위 4'), 3: ('I1', 'I1 학교식_예상 1'), 4: ('M4', '자체 (가장 가까운 M4)')}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '모든 값', '중근', '실근', '만나', '교점',
                '넓이', '둘러싸인', '부정적분', '역함수', '부등식', '주기', '|', '절댓값', '접선', '개수', '극한'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                          # 이동 꼴 없음
    assert not re.search(r'\\int_\{?[^}]{0,8}\}?\^\{?x|\\int_x', txt), no                           # 적분으로 정의된 함수 없음(18번 소재)
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
# 소재 글자(본문): 수직선 운동 2번 하나, 극값 3번 하나, 최대·최소 4번 하나
assert [n for n in IT if '수직선' in IT[n]['body'] or '속도' in IT[n]['body']] == [2]
assert [n for n in IT if '극' in IT[n]['body']] == [3]
assert [n for n in IT if '최댓값' in IT[n]['body']] == [4]

def num(v): return sp.Integer(v.strip())

def body_nums(no):
    b = re.sub(r'\^\{?\d+\}?', '', IT[no]['body'])          # 지수(적분 위끝 포함)는 빼고 본문에 쓰인 수
    return {sp.Integer(n) for n in re.findall(r'\d+', b)}

def chk(no, val, wrongs, step):
    ch = [num(c_) for c_ in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(d) == 1 and dd == step
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and abs(sp.nsimplify(val)) not in body_nums(no))
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 원문 풀이 =====
assert [s for s in solve(integrate(3*x**2 - 4, (x, 0, a)), a) if s > 0] == [2]                      # I51 = 2
xo = t**3 - 2*t**2 - 3*t
assert [s for s in solve(xo, t) if s > 0] == [3] and diff(xo, t).subs(t, 3) == 12                   # M18 = 12
fo = integrate(6*x**2 - 2*c*x, x) + 4
co = solve(fo.subs(x, 1) - c, c); assert co == [3] and fo.subs(c, 3).subs(x, 2) == 8                # I1 = 8
g = x**3/3 + x**2 - 3*x + 1
vals = [g.subs(x, v) for v in (-2, 1, 2)]; assert max(vals) - min(vals) == 9                        # M4 = 9
print('원문 풀이 OK (I51=2, M18=12, I1=8, M4=9)')

# ===== 1번 =====
e1 = integrate(3*x**2 + k*x, (x, 0, 2)); assert sp.expand(e1 - (8 + 2*k)) == 0
s1 = solve(e1, k); assert s1 == [-4]                                                                # 유일
w1 = solve(8 + (k*x**2).subs(x, 2), k); assert w1 == [-2]                                           # kx의 적분을 kx^2으로
chk(1, s1[0], w1, 1)
print('ABLATION 1 위끝 2: 필요(다른 값이면 k가 달라짐)')
print('ABLATION 1 정적분의 값 0: 필요(빼면 k가 정해지지 않음)')

# ===== 2번 =====
x2 = t**3 - t**2 - 2*t
assert factor(x2) == t*(t - 2)*(t + 1)
r2 = [s for s in solve(x2, t) if s > 0]; assert r2 == [2]                                           # 출발 후 다시 원점: 하나뿐
v2 = diff(x2, t); a2 = diff(v2, t)
assert v2.subs(t, 2) != 0                                                                           # 속도가 0이 아니므로 원점을 지남
val2 = a2.subs(t, 2); assert val2 == 10
w2 = v2.subs(t, 2); assert w2 == 6                                                                  # 속도를 답함
chk(2, val2, [w2], 1)
print('ABLATION 2 다시 원점을 지나는 순간: 필요(빼면 시각이 정해지지 않음)')
print('ABLATION 2 t≥0: 필요(빼면 t=-1도 후보, 가속도 -8)')

# ===== 3번 =====
f3 = integrate(12*x**2 - 4*c*x, x) + C
C3 = solve(f3.subs(x, 0) - 5, C); assert C3 == [5]
c3 = solve(f3.subs(C, 5).subs(x, 1) - c, c); assert c3 == [3]                                       # 자기참조: 유일
F3 = f3.subs({C: 5, c: 3}); fp = diff(F3, x)
assert factor(fp) == 12*x*(x - 1)
crit = solve(fp, x); assert crit == [0, 1]
assert diff(fp, x).subs(x, 1) > 0 and diff(fp, x).subs(x, 0) < 0                                    # x=1 극소, x=0 극대
val3 = F3.subs(x, 1); assert val3 == 3
w3 = F3.subs(x, 0); assert w3 == 5                                                                  # 극댓값을 답함
chk(3, val3, [w3], 1)
print('ABLATION 3 f(0)=5: 필요(빼면 f(1)=(4+C)/3이 정해지지 않음)')
print('ABLATION 3 f(1) 자기참조: 필요(계수가 정해지지 않으면 극소점을 모름)')

# ===== 4번 =====
f4 = x**3 - 3*x + a
cr = [s for s in solve(diff(f4, x), x) if 0 < s < 2]; assert cr == [1]
cand = {v: f4.subs(x, v) for v in (0, 1, 2)}
assert sp.simplify(cand[1] - cand[0]) < 0 and sp.simplify(cand[1] - cand[2]) < 0                    # a와 무관하게 최소는 x=1
a4 = solve(cand[1] - 1, a); assert a4 == [3]                                                        # 유일
vals4 = [cand[v].subs(a, 3) for v in (0, 1, 2)]
assert min(vals4) == 1
val4 = max(vals4); assert val4 == 5 and cand[2].subs(a, 3) == 5
w4 = cand[0].subs(a, 3); assert w4 == 3                                                             # f(0)=a를 최댓값으로
chk(4, val4, [w4], 1)
print('ABLATION 4 최솟값 1: 필요(빼면 a가 정해지지 않음)')
print('ABLATION 4 닫힌구간 [0, 2]: 필요(구간이 없으면 최댓값·최솟값이 없음)')
print('ALL OK')
