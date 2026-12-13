# -*- coding: utf-8 -*-
# p1.py (31회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기 · 소재 글자 · N제 수치와 다름
import os, re
import sympy as sp
from sympy import symbols, diff, integrate, solve, factor, Rational
x, t, a, p, q, h = symbols('x t a p q h', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 1, 3: 4, 4: 2}            # 분담표 ③ ① ④ ②
KEY = {1: ('J9', 'J9 후보_순위 5'), 2: ('I28', 'I28 후보_순위 3'), 3: ('M2', 'M2 후보_순위 4'), 4: ('I25', '자체 (가장 가까운 I25)')}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'class="fig"' not in it['body']
    assert ('cond' in it) == (no == 2)                                                              # 상자는 원문에 상자가 있는 2번뿐
    txt = it['body'] + ''.join(c_[1] for c_ in it.get('cond', []))
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '모든 값', '중근', '실근', '만나', '교점',
                '부정적분', '역함수', '부등식', '주기', '|', '절댓값', '접선', '개수', '수직선', '속도'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                          # 이동 꼴 없음
    assert not re.search(r'\\int_\{?[^}]{0,8}\}?\^\{?x|\\int_x', txt), no                           # 적분으로 정의된 함수 없음
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
# 소재 글자(본문): 넓이 1번 하나, 최대·최소 3번 하나, 극한 2번 하나
full = {n: IT[n]['body'] + ''.join(c_[1] for c_ in IT[n].get('cond', [])) for n in IT}
assert [n for n in IT if '넓이' in full[n] or '둘러싸인' in full[n]] == [1]
assert [n for n in IT if '최댓값' in full[n] or '최솟값' in full[n]] == [3]
assert [n for n in IT if '\\lim' in full[n]] == [2]
assert [n for n in IT if '극' in full[n]] == []

def num(v):
    m_ = re.fullmatch(r'\\dfrac\{(-?\d+)\}\{(\d+)\}', v.strip())
    return Rational(int(m_.group(1)), int(m_.group(2))) if m_ else sp.Integer(v.strip())

def body_nums(no):
    b = re.sub(r'\^\{?-?\d+\}?', '', full[no])              # 지수(적분 위끝 포함)는 빼고 본문에 쓰인 수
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

def area(f1, f2):
    """두 곡선으로 둘러싸인 부분의 넓이(교점 사이마다 절댓값)."""
    r = sorted(set(solve(f1 - f2, x)))
    return sum(abs(integrate(f1 - f2, (x, r[i], r[i + 1]))) for i in range(len(r) - 1)), r

# ===== 원문 풀이 =====
assert area(3*x**3 - 7*x**2, -x**2) == (4, [0, 2])                                                  # J9 = 4
fo = x**4 + p*x**2 + q
so = solve([fo.subs(x, 0) - 1, diff(fo, x).subs(x, 1)], [p, q]); assert fo.subs(so).subs(x, 2) == 9  # I28 = 9
g = -x**3 + 3*x**2 + a
ao = solve(max(g.subs(x, 1), g.subs(x, 2), g.subs(x, 4), key=lambda e: e.subs(a, 0)) - 8, a); assert ao == [4]
assert min(g.subs(a, 4).subs(x, v) for v in (1, 2, 4)) == -12                                       # M2 = -12
qo, ro = sp.div(3*x**4 - 3*x, x - 1, x); assert ro == 0 and integrate(qo, (x, -2, 2)) == 16         # I25 = 16
print('원문 풀이 OK (J9=4, I28=9, M2=-12, I25=16)')

# ===== 1번 =====
c1, c2 = 12*x**3 - 10*x**2, 2*x**2
val1, r1 = area(c1, c2)
assert r1 == [0, 1] and factor(c1 - c2) == 12*x**2*(x - 1)                                          # 만나는 곳 둘뿐 → 둘러싸인 부분 하나
assert all((c2 - c1).subs(x, v) > 0 for v in (Rational(1, 4), Rational(1, 2), Rational(3, 4)))      # 0<x<1에서 y=2x^2이 위
assert val1 == integrate(12*x**2 - 12*x**3, (x, 0, 1)) == 1
w1 = integrate(c1 + c2, (x, 0, 1)); assert w1 == Rational(1, 3) == 3 - Rational(8, 3)               # 뺄 때 부호 실수: 12x^3-8x^2
assert Rational(12 * 1**3, 6) == 2 != val1                                                          # 이차함수 넓이 공식 오적용은 정답과 다름
chk(1, val1, [w1], Rational(1, 3))
print('ABLATION 1 곡선 y=2x^2: 필요(빼면 둘러싸인 부분이 정해지지 않음)')

# ===== 2번 =====
f2 = x**4 + p*x**2 + q                                                                              # (가): 홀수차 계수 0
gen = x**4 + symbols('b3')*x**3 + p*x**2 + symbols('b1')*x + q
even = solve(sp.Poly(gen.subs(x, -x) - gen, x).coeffs(), [symbols('b3'), symbols('b1')], dict=True)
assert even == [{symbols('b3'): 0, symbols('b1'): 0}]
lim2 = sp.limit(integrate(diff(f2, x).subs(x, t), (t, 1, 1 + h)) / h, h, 0)
assert sp.expand(lim2 - (4 + 2*p)) == 0                                                             # 극한 = f'(1)
s2 = solve([f2.subs(x, 0) - 3, lim2 - 6], [p, q], dict=True); assert s2 == [{p: 1, q: 3}]           # 유일
val2 = f2.subs(s2[0]).subs(x, 2); assert val2 == 23
sw = solve([f2.subs(x, 0) - 3, f2.subs(x, 1) - 6], [p, q], dict=True)                               # 극한을 f(1)로 읽음
w2 = f2.subs(sw[0]).subs(x, 2); assert w2 == 27
chk(2, val2, [w2], 1)
print('ABLATION 2 (가): 필요(빼면 삼차·일차 계수가 정해지지 않음)')
print('ABLATION 2 (나) f(0)=3: 필요(빼면 상수항이 정해지지 않음)')
print('ABLATION 2 (나) 극한값 6: 필요(빼면 p가 정해지지 않음)')
print('ABLATION 2 최고차항의 계수 1: 필요(빼면 f(2)가 정해지지 않음)')

# ===== 3번 =====
f3 = -x**3 + 3*x**2 + a
assert [s_ for s_ in solve(diff(f3, x), x) if 1 < s_ < 2] == [] and diff(f3, x).subs(x, Rational(3, 2)) > 0   # [1, 2]에서 증가
cand = {v: f3.subs(x, v) for v in (1, 2)}
a3 = solve(cand[2] - 9, a); assert a3 == [5]                                                        # 유일
val3 = cand[1].subs(a, 5); assert val3 == 7
w3 = a3[0]; assert w3 == 5                                                                          # a의 값을 답함
chk(3, val3, [w3], 1)
print('ABLATION 3 최댓값 9: 필요(빼면 a가 정해지지 않음)')
print('ABLATION 3 닫힌구간 [1, 2]: 필요(구간이 없으면 최댓값·최솟값이 없음)')

# ===== 4번 =====
q4, r4 = sp.div(3*x**4 + 3*x, x + 1, x)
assert r4 == 0 and sp.expand(q4 - (3*x**3 - 3*x**2 + 3*x)) == 0 and sp.degree(q4, x) == 3           # 삼차함수 하나로 정해짐
val4 = integrate(q4, (x, 0, 2)); assert val4 == 10 == 12 - 8 + 6
w4 = 12 - 8 + (3*x**2).subs(x, 2); assert w4 == 16                                                  # 3x의 부정적분을 3x^2으로
assert integrate(3*x**3 + 3*x**2 + 3*x, (x, 0, 2)) == 26 and q4.subs(x, 2) == 18                    # 선지 밖 실수 값
assert '\\int_{0}^{2}' in IT[4]['body'] and '\\int_{-' not in IT[4]['body']                        # 대칭 구간 아님(7번 장치와 겹치지 않음)
chk(4, val4, [w4], 2)
print('ABLATION 4 항등식: 필요(빼면 f가 정해지지 않음)')
print('ABLATION 4 삼차함수: 군더더기 아님(항등식에서 f의 차수가 따라 나오지만 원문 표현 그대로 둠)')

# ===== 인쇄된 N제와 수치가 다름 =====
ND = '/home/user/Finale/output/N제'
if os.path.isdir(ND):
    import glob
    nj = ''.join(open(f_, encoding='utf-8').read() for f_ in glob.glob(os.path.join(ND, '미적분1_기말_N제_0*.md')))
    def sec(k):                                                                                     # 그 키의 문제 절 + 해설 절
        return ''.join(m.group(0) for m in re.finditer(r'^## ' + k + r'\b.*?(?=^## |\Z)', nj, re.S | re.M))
    for k, s in (('J9', r'12x^3-10x^2'), ('I25', r'3x^4+3x'), ('I28', r'f(0)=3'), ('M2', r'[1,\ 3]')):
        assert sec(k) and s not in sec(k), (k, s)
    print('N제 대조 OK(같은 키 절에 곡선·항등식·f(0)=3·구간 [1, 2] 없음)')
print('ALL OK')
