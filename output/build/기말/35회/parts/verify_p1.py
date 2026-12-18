# -*- coding: utf-8 -*-
# p1.py (35회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기 · 소재 글자 · N제·앞 회차 수치와 다름
import os, re, glob
import sympy as sp
from sympy import symbols, diff, integrate, solve, Rational
x, t, a, C = symbols('x t a C', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 1, 3: 4, 4: 2}            # 분담표 ③ ① ④ ②
KEY = {1: ('M46', 'M46 후보_순위 1'), 2: ('D54', 'D54 후보_순위 1'), 3: ('I50', 'I50 후보_순위 1'), 4: ('M2', 'M2 후보_순위 1')}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '모든 값', '중근', '실근', '만나', '교점',
                '넓이', '둘러싸인', '주기', '|', '절댓값', '접선', '부등식', '\\lim', '미분가능', '극'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                          # 이동 꼴 없음
    assert not re.search(r"[fg]\([fg]\(", txt) and '8-f(' not in txt, no                             # 합성·8−f(x)로 잇기(17번) 없음
    assert '\\int' not in txt, no                                                                   # 정적분 함수(18번 장치) 없음
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
# 소재 글자(본문): 수직선 운동 1번, 역함수 2번, 부정적분 3번, 닫힌구간 최대·최소 4번 — 이웃끼리 겹치지 않음
full = {n: IT[n]['body'] for n in IT}
assert [n for n in IT if '수직선' in full[n] or '가속도' in full[n]] == [1]
assert [n for n in IT if '역함수' in full[n]] == [2]
assert [n for n in IT if '부정적분' in full[n]] == [3]
assert [n for n in IT if '최솟값' in full[n] or '닫힌구간' in full[n]] == [4]

def body_nums(no):
    b = re.sub(r'\^\{?-?\d+\}?', '', full[no])              # 지수는 빼고 본문에 쓰인 수
    b = b.replace(r'\dfrac13', ' 1 3 ')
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
po = t**3 - 5*t**2 + 6*t
assert diff(po, t, 2).subs(t, 3) == 8                                                                # M46 = 8
fo = Rational(1, 3)*x**3 - a*x**2 + 3*a*x
assert sp.solve_univariate_inequality(sp.discriminant(diff(fo, x), x) <= 0, a, relational=False) == sp.Interval(0, 3)   # D54 = 3
assert (integrate(4*x**3 - 2*x, x) + 4).subs(x, 2) == 16                                             # I50 = 16
go = -x**3 + 3*x**2 + a
assert sorted(solve(diff(go, x), x)) == [0, 2]
vo = [go.subs(x, r) - a for r in (1, 2, 4)]; ao = solve(a + max(vo) - 8, a)[0]
assert ao == 4 and ao + min(vo) == -12                                                               # M2 = -12
print('원문 풀이 OK (M46=8, D54=3, I50=16, M2=-12)')

# ===== 1번 =====
assert 'x=t^3-4t^2+6t' in IT[1]['body'] and 't=3' in IT[1]['body'] and '가속도는?' in IT[1]['body']
p1 = t**3 - 4*t**2 + 6*t
assert sp.expand(diff(p1, t, 2) - (6*t - 8)) == 0
val1 = diff(p1, t, 2).subs(t, 3); assert val1 == 10
w1 = diff(p1, t).subs(t, 3); assert w1 == 9                                                          # 속도
chk(1, val1, [w1, diff(po, t, 2).subs(t, 3)], 1)
print('ABLATION 1 시각 t=3: 필요(빼면 가속도 6t-8의 값이 정해지지 않음)')

# ===== 2번 =====
assert r'f(x)=\dfrac13x^3-2ax^2+16ax' in IT[2]['body'] and '역함수가 존재' in IT[2]['body'] and '최댓값은?' in IT[2]['body']
f2 = Rational(1, 3)*x**3 - 2*a*x**2 + 16*a*x
d2 = diff(f2, x); assert sp.expand(d2 - (x**2 - 4*a*x + 16*a)) == 0
D4 = sp.discriminant(d2, x)/4; assert sp.expand(D4 - 4*a*(a - 4)) == 0
S2 = sp.solve_univariate_inequality(D4 <= 0, a, relational=False); assert S2 == sp.Interval(0, 4)
for av in (0, 2, 4):                                                                                 # 범위 안: 도함수가 음이 되지 않음(증가 → 역함수 존재)
    assert sp.minimum(d2.subs(a, av), x, sp.S.Reals) >= 0
for av in (Rational(-1, 2), Rational(9, 2), 5):                                                      # 범위 밖: 도함수의 부호가 바뀜(역함수 없음)
    assert sp.minimum(d2.subs(a, av), x, sp.S.Reals) < 0
val2 = S2.sup; assert val2 == 4
w2 = sp.solve_univariate_inequality(2*a**2 - 16*a <= 0, a, relational=False).sup; assert w2 == 8     # (2a)^2을 2a^2으로
chk(2, val2, [w2], 1)
print('ABLATION 2 역함수가 존재: 필요(빼면 a의 범위가 없음) / 최댓값: 필요(범위 0≤a≤4에서 한 값을 고름)')

# ===== 3번 =====
assert 'f(x)=4x^3-6x' in IT[3]['body'] and 'F(0)=3' in IT[3]['body'] and 'F(2)' in IT[3]['body']
F3 = integrate(4*x**3 - 6*x, x) + C
c3 = solve(F3.subs(x, 0) - 3, C); assert c3 == [3]
val3 = F3.subs({C: 3, x: 2}); assert val3 == 7
w3 = F3.subs({C: 0, x: 2}); assert w3 == 4                                                           # 적분상수 빠뜨림
chk(3, val3, [w3], 1)
print('ABLATION 3 F(0)=3: 필요(빼면 적분상수가 정해지지 않음)')

# ===== 4번 =====
assert r'[-1,\ 1]' in IT[4]['body'] and 'f(x)=-2x^3+3x^2+a' in IT[4]['body'] and r'최댓값이 \(9\)' in IT[4]['body']
f4 = -2*x**3 + 3*x**2 + a
assert sorted(solve(diff(f4, x), x)) == [0, 1]
vals = {r: f4.subs(x, r) - a for r in (-1, 0, 1)}; assert vals == {-1: 5, 0: 0, 1: 1}
a4 = solve(a + max(vals.values()) - 9, a); assert a4 == [4]                                          # a는 하나
g4 = f4.subs(a, 4)
M = sp.maximum(g4, x, sp.Interval(-1, 1)); m = sp.minimum(g4, x, sp.Interval(-1, 1)); assert (M, m) == (9, 4)
w4 = g4.subs(x, 1); assert w4 == 5                                                                   # 두 끝값만 견줌
hab = solve(f4.subs(x, 1) - 9, a)[0]; assert hab == 8 and str(hab) not in IT[4]['choices']           # x=1에서의 값을 최댓값으로 잡으면 a=8, m=8: 선지에 없음
chk(4, m, [w4], 1)
print('ABLATION 4 최댓값 9: 필요(빼면 a가 정해지지 않음) / 닫힌구간 [-1, 1]: 필요(구간을 [-1, 2]로 바꾸면 m=%s)' % sp.minimum(g4, x, sp.Interval(-1, 2)))

# ===== 인쇄된 N제·앞 회차와 수치가 다름 =====
SS = {'M46': (r't^3-4t^2+6t',), 'D54': (r'-2ax^2+16ax',), 'I50': (r'4x^3-6x\)', r'F(0)=3'), 'M2': (r'-2x^3+3x^2+a', r'[-1,\ 1]')}
ND = '/home/user/Finale/output/N제'
if os.path.isdir(ND):
    nj = ''.join(open(f_, encoding='utf-8').read() for f_ in glob.glob(os.path.join(ND, '미적분1_기말_N제_0*.md')))
    def sec(k_):
        return ''.join(m_.group(0) for m_ in re.finditer(r'^## ' + k_ + r'\b.*?(?=^## |\Z)', nj, re.S | re.M))
    for k_, ss in SS.items():
        assert sec(k_) and all(s not in sec(k_) for s in ss), (k_, ss)
    print('N제 대조 OK(같은 키 절에 t^3-4t^2+6t · -2ax^2+16ax · 4x^3-6x · -2x^3+3x^2+a 없음)')
PD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for f_ in glob.glob(os.path.join(PD, '*', 'parts', 'p*.py')):
    if os.sep + '35회' + os.sep in f_: continue
    n2 = {'_P': os.path.dirname(f_)}
    try: exec(open(f_, encoding='utf-8').read(), n2)
    except Exception: continue
    for q in list(n2.get('ITEMS', {}).values()) + list(n2.get('SITEMS', {}).values()):
        if not isinstance(q, dict): continue
        b = str(q.get('body', ''))
        for s in (r'x=t^3-4t^2+6t', r'-2ax^2+16ax', r'f(x)=4x^3-6x\)', r'-2x^3+3x^2+a'):
            assert s not in b, (f_, s)
print('앞 회차 대조 OK(본문에 같은 식 없음)')
# ===== 같은 회차 다른 parts와 장치·소재 대조(있는 파일만) =====
HERE = os.path.dirname(os.path.abspath(__file__)); oth = {}
for f_ in sorted(glob.glob(os.path.join(HERE, 'p*.py'))):
    if os.path.basename(f_) in ('p1.py', 'p6.py'): continue
    n2 = {'_P': HERE}
    try: exec(open(f_, encoding='utf-8').read(), n2)
    except Exception as e_: print('대조 건너뜀', os.path.basename(f_), type(e_).__name__); continue
    for k_, q in list(n2.get('ITEMS', {}).items()) + list(n2.get('SITEMS', {}).items()):
        oth[k_] = str(q.get('body', '')) + ' '.join(str(c_[1]) for c_ in (q.get('cond') or [])) + ' '.join(str(s_[0]) for s_ in (q.get('subs') or []))
for k_, b in oth.items():
    for s in (r't^3-4t^2+6t', r'-2ax^2+16ax', r'4x^3-6x\)', r'-2x^3+3x^2'):
        assert s not in b, (k_, s)
    assert '가속도' not in b or k_ == 9, (k_, '가속도')                                                # 가속도 글자는 1번과 9번(원문 J70)에만
    assert not ('역함수' in b), (k_, '역함수')
if 5 in oth:
    assert not ('닫힌구간' in oth[5] and '최댓값' in oth[5]), '5번과 4번 겉 소재 겹침(닫힌구간 최대·최소)'
    assert '수직선' not in oth[5] and '부정적분' not in oth[5]
print('같은 회차 대조 OK(대조한 번호: %s)' % sorted(map(str, oth)))
print('ALL OK')
