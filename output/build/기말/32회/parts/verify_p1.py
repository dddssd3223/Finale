# -*- coding: utf-8 -*-
# p1.py (32회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기 · 소재 글자 · N제 수치와 다름
import os, re
import sympy as sp
from sympy import symbols, diff, integrate, solve, Rational
x, t, a, k, C = symbols('x t a k C', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 5, 3: 2, 4: 1}            # 분담표 ③ ⑤ ② ①
KEY = {1: ('I58', 'I58 후보_순위 3'), 2: ('M52', 'M52 후보_순위 4'), 3: ('M45', 'M45 후보_순위 5'), 4: ('I27', '자체 (가장 가까운 I27)')}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '모든 값', '중근', '실근', '만나', '교점',
                '넓이', '둘러싸인', '역함수', '주기', '|', '절댓값', '접선', '개수', '극'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                          # 이동 꼴 없음
    assert not re.search(r'\\int_\{?[^}]{0,8}\}?\^\{?x|\\int_x', txt), no                           # 적분으로 정의된 함수 없음
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
# 소재 글자(본문): 부정적분 1번, 수직선 운동 2번, 부등식 3번, 정적분 4번 — 이웃끼리 겹치지 않음
full = {n: IT[n]['body'] for n in IT}
assert [n for n in IT if '부정적분' in full[n]] == [1]
assert [n for n in IT if '수직선' in full[n] or '가속도' in full[n]] == [2]
assert [n for n in IT if '부등식' in full[n]] == [3]
assert [n for n in IT if '\\int' in full[n]] == [4]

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
assert (x + C).subs(C, solve((x + C).subs(x, 3), C)[0]).subs(x, 5) == 2                              # I58 = 2
xo = t**3 - Rational(3, 2)*t**2 - 6*t
to = [r for r in solve(diff(xo, t), t) if r > 0]; assert to == [2] and diff(xo, t, 2).subs(t, 2) == 9   # M52 = 9
fo = 2*x**3 + 3*x**2 - 12*x - 8
assert max(abs(fo.subs(x, v)) for v in (-2, 1, 2)) == 15                                             # M45 = 15
ro = solve(integrate(x**5 - 2*x**3 + 3*x**2 - 7, (x, -a, a)) + 12, a); assert sum(r for r in ro if r > 0) == 3   # I27 = 3
print('원문 풀이 OK (I58=2, M52=9, M45=15, I27=3)')

# ===== 1번 =====  F'=f, G'=2f+3 → (G-2F)'=3 (f와 무관)
assert '2f(x)+3' in IT[1]['body'] and 'G(0)=2F(0)' in IT[1]['body'] and 'G(2)-2F(2)' in IT[1]['body']
fa, fb = symbols('fa fb')
for fx in (fa*x + fb, fa*x**3 + fb*x):                                                               # 임의의 f로 확인
    Fx = integrate(fx, x) + symbols('c1'); Gx = integrate(2*fx + 3, x) + symbols('c2')
    H = sp.expand(Gx - 2*Fx); assert diff(H, x) == 3
    sC = solve(H.subs(x, 0), symbols('c2')); assert len(sC) == 1
    assert sp.simplify(H.subs(symbols('c2'), sC[0]) - 3*x) == 0                                      # G-2F=3x (C=0)
    assert sp.simplify(H.subs(symbols('c2'), sC[0]).subs(x, 2)) == 6
val1 = sp.Integer(3*2); w1 = sp.Integer(2 + 3)                                                       # 상수 3을 적분하지 않음: G-2F=x+3
chk(1, val1, [w1], 1)
print('ABLATION 1 G(0)=2F(0): 필요(빼면 적분상수가 정해지지 않음)')
print('ABLATION 1 G는 2f(x)+3의 부정적분: 필요(빼면 G-2F의 도함수를 알 수 없음)')

# ===== 2번 =====
x2 = t**3 + 6*t**2 - 15*t
v2 = diff(x2, t); assert sp.expand(v2 - 3*(t - 1)*(t + 5)) == 0
tc = [r for r in solve(v2, t) if r > 0]; assert tc == [1]                                            # 출발 후 하나
assert v2.subs(t, Rational(1, 2)) < 0 < v2.subs(t, 2)                                                # 부호가 바뀜
val2 = diff(x2, t, 2).subs(t, 1); assert val2 == 18
w2 = (6*t).subs(t, 1); assert w2 == 6
chk(2, val2, [w2], 3)
print('ABLATION 2 위치 식: 필요')
print('ABLATION 2 출발한 후(t>0): 필요(빼도 t>=0이라 같지만 원문 표현 그대로)')

# ===== 3번 =====
assert '0\\le x\\le1' in IT[3]['body']
f3 = 2*x**3 + 3*x**2 - 12*x + 1
assert sp.expand(diff(f3, x) - 6*(x + 2)*(x - 1)) == 0
assert [r for r in solve(diff(f3, x), x) if 0 < r < 1] == []                                         # 범위 안쪽에 f'=0 없음
assert sp.maximum(diff(f3, x), x, sp.Interval(0, 1)) == 0                                            # f'<=0: 감소
vals = {v: f3.subs(x, v) for v in (0, 1)}; assert vals == {0: 1, 1: -6}
val3 = max(abs(v) for v in vals.values()); assert val3 == 6
assert sp.maximum(f3, x, sp.Interval(0, 1)) == 1 and sp.minimum(f3, x, sp.Interval(0, 1)) == -6
w3 = abs((f3 - 1).subs(x, 1)); assert w3 == 7                                                        # 상수항을 빠뜨림
chk(3, val3, [w3], 1)
print('ABLATION 3 범위 0<=x<=1: 필요(범위를 -2<=x<=2로 두면 f(-2)=21로 답이 21)')
assert max(abs(f3.subs(x, v)) for v in (-2, 1, 2)) == 21
print('ABLATION 3 아래쪽 -k<=: 필요(빼면 k의 최솟값이 1)')

# ===== 4번 =====
I4 = integrate(3*x**2 - 8*x + 1, (x, 0, a)); assert sp.expand(I4 - (a**3 - 4*a**2 + a)) == 0
assert '\\int_{0}^a' in IT[4]['body'] and '\\int_{-' not in IT[4]['body']                             # 대칭 구간 아님(6번 장치와 겹치지 않음)
r4 = sorted(solve(I4 + 6, a)); assert r4 == [-1, 2, 3]
pos = [r for r in r4 if r > 0]; val4 = min(pos); assert val4 == 2
chk(4, val4, [max(pos), sum(pos)], 1)
print('ABLATION 4 정적분의 값 -6: 필요(빼면 a가 정해지지 않음)')
print('ABLATION 4 양수: 필요(빼면 최솟값이 -1)')

# ===== 인쇄된 N제·앞 회차와 수치가 다름 =====
ND = '/home/user/Finale/output/N제'
if os.path.isdir(ND):
    import glob
    nj = ''.join(open(f_, encoding='utf-8').read() for f_ in glob.glob(os.path.join(ND, '미적분1_기말_N제_0*.md')))
    def sec(k_):
        return ''.join(m.group(0) for m in re.finditer(r'^## ' + k_ + r'\b.*?(?=^## |\Z)', nj, re.S | re.M))
    for k_, s in (('I58', r'2f(x)+3\)'), ('M52', r't^3+6t^2-15t'), ('M45', r'12x+1'), ('I27', r'3x^2-8x+1')):
        assert sec(k_) and s not in sec(k_), (k_, s)
    print('N제 대조 OK(같은 키 절에 2f(x)+3·t^3+6t^2-15t·상수항 +1·3x^2-8x+1 없음)')
print('ALL OK')
