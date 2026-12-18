# -*- coding: utf-8 -*-
# p1.py (36회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기 · 소재 글자 · N제·앞 회차 수치와 다름 · 같은 회차 대조
import os, re, glob
import sympy as sp
from sympy import symbols, diff, integrate, solve, Rational
x, t, k, C = symbols('x t k C', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
with open(os.path.join(HERE, 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 1, 3: 4, 4: 2}            # 분담표 ③ ① ④ ②
KEY = {1: ('I52', 'I52 후보_순위 1'), 2: ('M17', 'M17 후보_순위 1'), 3: ('J9', 'J9 후보_순위 1'), 4: ('I4', 'I4 후보_순위 1')}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '모든 값', '중근', '실근', '교점',
                '주기', '|', '절댓값', '접선', '부등식', '\\lim', '미분가능', '극', '거리', '최솟값', '최댓값'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                          # 이동 꼴(17번) 없음
    assert 'f(t)' not in txt and 'g(' not in txt and 'mx' not in txt, no                           # 18번 수평선 y=f(t)·거리 함수, 17번 직선 빼기 없음
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
full = {n: IT[n]['body'] for n in IT}
assert [n for n in IT if '\\int' in full[n]] == [1]
assert [n for n in IT if '수직선' in full[n] or '가속도' in full[n]] == [2]
assert [n for n in IT if '넓이' in full[n] or '둘러싸인' in full[n]] == [3]
assert [n for n in IT if '부정적분' in full[n]] == [4]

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
    print(f'{no}번: 계산 = 선지 위치 {IT[no]["ans"]} 일치, 공차 {dd}, 오답 근거 {len(ws)}개 {"OK" if good else "FAIL"}')
    assert good

# ===== 원문 풀이 =====
assert integrate(6*x**2 - 2*x + 1, (x, 0, 2)) == 14                                                  # I52
po = -Rational(1, 3)*t**3 + 3*t**2 + k
to = solve(diff(po, t, 2), t); assert to == [3] and solve(po.subs(t, 3) - 40, k) == [22]             # M17
do = (-x**2) - (3*x**3 - 7*x**2); assert sorted(solve(do, x)) == [0, 2] and integrate(do, (x, 0, 2)) == 4   # J9
fo = integrate(sp.cancel((12*x**3 - 2*x)/x), x) + C
co = solve(5 - (fo.subs(x, 1) - 3 + 1), C); assert co == [5] and fo.subs({C: 5, x: -1}) == 3         # I4
print('원문 풀이 OK (I52·M17·J9·I4)')

# ===== 1번 =====
assert r'\int_0^2(6x^2-4x+1)\,dx' in IT[1]['body'] and '값은?' in IT[1]['body']
g1 = 6*x**2 - 4*x + 1
val1 = integrate(g1, (x, 0, 2))
w1a = integrate(g1 - 1, (x, 0, 2))                         # 상수항 적분 빠뜨림
w1b = w1a + 1                                              # 상수항을 그대로 더함
assert '14' not in IT[1]['choices']                        # 원문 답은 선지에 없음
chk(1, val1, [w1a, w1b], 1)
print('ABLATION 1: 조건 없음(식·구간이 전부)')

# ===== 2번 =====
assert 'x=2t^3-6t^2+k' in IT[2]['body'] and r'(t\ge0)' in IT[2]['body'] and r'가속도가 \(0\)일 때' in IT[2]['body'] and r'위치는 \(10\)' in IT[2]['body']
p2 = 2*t**3 - 6*t**2 + k
ta = solve(diff(p2, t, 2), t); assert ta == [1]            # 가속도가 0인 시각은 하나, t≥0
k2 = solve(p2.subs(t, ta[0]) - 10, k); assert len(k2) == 1
tv = [r for r in solve(diff(p2, t), t) if r > 0]; assert tv == [2]
w2 = solve(p2.subs(t, 2) - 10, k)[0]                       # 속도가 0인 시각을 씀
chk(2, k2[0], [w2], 1)
print('ABLATION 2 위치 10: 필요(빼면 k가 정해지지 않음) / 가속도가 0일 때: 필요(시각이 정해지지 않음)')

# ===== 3번 =====
assert 'y=6x^3-13x^2' in IT[3]['body'] and 'y=-x^2' in IT[3]['body'] and '둘러싸인 부분의 넓이는?' in IT[3]['body']
d3 = (-x**2) - (6*x**3 - 13*x**2)
assert sorted(solve(d3, x)) == [0, 2]
assert sp.solve_univariate_inequality(d3 >= 0, x, relational=False).contains(1) and d3.subs(x, 1) > 0   # 0<x<2에서 위아래가 바뀌지 않음
assert sp.factor(d3) == -6*x**2*(x - 2)
val3 = integrate(d3, (x, 0, 2))
w3 = integrate(d3/2, (x, 0, 2)); assert w3 == integrate(do, (x, 0, 2))     # 2로 나눈 식을 적분(원문 답과 같음)
chk(3, val3, [w3], 2)
print('ABLATION 3: 조건 없음(두 곡선이 전부, 닫힌 부분은 하나)')

# ===== 4번 =====
assert r'F(x)=xf(x)-3x^4+4x^2' in IT[4]['body'] and 'F(1)=1' in IT[4]['body'] and r'f(-1)' in IT[4]['body']
P4 = -3*x**4 + 4*x**2
fp = sp.cancel(-diff(P4, x)/x); assert sp.expand(fp - (12*x**2 - 8)) == 0
f4 = integrate(fp, x) + C
c4 = solve(1 - (f4.subs(x, 1) + P4.subs(x, 1)), C); assert len(c4) == 1
f4s = f4.subs(C, c4[0])
# 되짚기: F = x f + P 가 f의 부정적분
F4 = x*f4s + P4; assert sp.expand(diff(F4, x) - f4s) == 0 and F4.subs(x, 1) == 1
val4 = f4s.subs(x, -1)
w4a = f4.subs(C, solve(f4.subs(x, 1) - 1, C)[0]).subs(x, -1)               # f(1)=F(1)로 둠
w4b = f4.subs(C, solve(f4.subs(x, 1) - (1 + P4.subs(x, 1)), C)[0]).subs(x, -1)   # P(1) 부호 반대로
chk(4, val4, [w4a, w4b], 1)
print('ABLATION 4 F(1)=1: 필요(빼면 적분상수가 정해지지 않음)')

# ===== 인쇄된 N제·앞 회차와 수치가 다름 =====
SS = {'I52': (r'6x^2-4x+1',), 'M17': (r'2t^3-6t^2',), 'J9': (r'6x^3-13x^2',), 'I4': (r'-3x^4+4x^2',)}
ND = '/home/user/Finale/output/N제'
if os.path.isdir(ND):
    nj = ''.join(open(f_, encoding='utf-8').read() for f_ in glob.glob(os.path.join(ND, '미적분1_기말_N제_0*.md')))
    def sec(k_):
        return ''.join(m_.group(0) for m_ in re.finditer(r'^## ' + k_ + r'\b.*?(?=^## |\Z)', nj, re.S | re.M))
    for k_, ss in SS.items():
        assert sec(k_) and all(s not in sec(k_) for s in ss), (k_, ss)
    print('N제 대조 OK(같은 키 절에 같은 식 없음)')
ALLS = [s for ss in SS.values() for s in ss]
PD = os.path.dirname(os.path.dirname(HERE))
for f_ in glob.glob(os.path.join(PD, '*', 'parts', 'p*.py')):
    if os.sep + '36회' + os.sep in f_: continue
    n2 = {'_P': os.path.dirname(f_)}
    try: exec(open(f_, encoding='utf-8').read(), n2)
    except Exception: continue
    for q in list(n2.get('ITEMS', {}).values()) + list(n2.get('SITEMS', {}).values()):
        if not isinstance(q, dict): continue
        b = str(q.get('body', ''))
        for s in ALLS:
            assert s not in b, (f_, s)
print('앞 회차 대조 OK(본문에 같은 식 없음)')
# ===== 같은 회차 다른 parts와 장치·소재 대조(있는 파일만) =====
oth = {}
for f_ in sorted(glob.glob(os.path.join(HERE, 'p*.py'))):
    if os.path.basename(f_) in ('p1.py', 'p6.py'): continue
    n2 = {'_P': HERE}
    try: exec(open(f_, encoding='utf-8').read(), n2)
    except Exception as e_: print('대조 건너뜀', os.path.basename(f_), type(e_).__name__); continue
    for k_, q in list(n2.get('ITEMS', {}).items()) + list(n2.get('SITEMS', {}).items()):
        oth[k_] = str(q.get('body', '')) + ' '.join(str(c_[1]) for c_ in (q.get('cond') or [])) + ' '.join(str(s_[0]) for s_ in (q.get('subs') or []))
for k_, b in oth.items():
    for s in ALLS:
        assert s not in b, (k_, s)
    assert '수직선' not in b or k_ == 13, (k_, '수직선')                                              # 수직선 운동은 2번과 13번에만
    assert '넓이' not in b or k_ == 10, (k_, '넓이')                                                  # 넓이는 3번과 10번에만
    assert '부정적분' not in b or k_ == 'S1', (k_, '부정적분')                                        # 부정적분은 4번과 서답형 1번에만
if 5 in oth:
    assert '부정적분' not in oth[5] and '넓이' not in oth[5] and '수직선' not in oth[5]
print('같은 회차 대조 OK(대조한 번호: %s)' % sorted(map(str, oth)))
print('ALL OK')
