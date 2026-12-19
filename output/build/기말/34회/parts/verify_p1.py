# -*- coding: utf-8 -*-
# p1.py (34회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기 · 소재 글자 · N제·앞 회차 수치와 다름
import os, re, glob
import sympy as sp
from sympy import symbols, diff, integrate, solve, Rational
x, t, a = symbols('x t a', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 3, 2: 5, 3: 2, 4: 1}            # 분담표 ③ ⑤ ② ①
KEY = {1: ('I54', 'I54 후보_순위 1'), 2: ('D55', 'D55 후보_순위 1'), 3: ('M47', 'M47 후보_순위 1'), 4: ('M4', 'M4 후보_순위 1')}
assert sorted(IT) == [1, 2, 3, 4]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '모든 값', '중근', '실근', '만나', '교점',
                '넓이', '둘러싸인', '역함수', '주기', '|', '절댓값', '접선', '부등식', '\\lim', '미분가능'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                          # 이동 꼴 없음
    assert not re.search(r"[fg]\([fg]\(", txt) and '2f(' not in txt, no                             # 합성·점대칭 이어 붙이기(17·18번 장치) 없음
    assert not re.search(r'\\int_\{?[^}]{0,8}\}?\^\{?x|\\int_x', txt), no                           # 적분으로 정의된 함수 없음
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
# 소재 글자(본문): 정적분 1번, 극값 2번, 수직선 운동 3번, 닫힌구간 최대·최소 4번 — 이웃끼리 겹치지 않음, 같은 쪽 수직선 운동 하나
full = {n: IT[n]['body'] for n in IT}
assert [n for n in IT if '\\int' in full[n]] == [1]
assert [n for n in IT if '극' in full[n]] == [2]
assert [n for n in IT if '수직선' in full[n] or '속도' in full[n]] == [3]
assert [n for n in IT if '최댓값' in full[n] or '최솟값' in full[n]] == [4]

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
assert solve(integrate(4*x**3 + a, (x, 0, 1)) - 8, a) == [7]                                         # I54 = 7
fo = x**3 + a*x + 9; ao = solve(diff(fo, x).subs(x, -1), a); assert ao == [-3] and fo.subs({a: -3, x: 1}) == 7   # D55 = 7
assert solve(diff(-t**2 + 4*t, t), t) == [2]                                                         # M47 = 2
f4o = Rational(1, 3)*x**3 + x**2 - 3*x + 1
co = [r for r in solve(diff(f4o, x), x) if -2 <= r <= 2] + [-2, 2]; vo = [f4o.subs(x, r) for r in co]
assert max(vo) - min(vo) == 9                                                                        # M4 = 9
print('원문 풀이 OK (I54=7, D55=7, M47=2, M4=9)')

# ===== 1번 =====
assert r'\int_0^2(x^3+a)\,dx=14' in IT[1]['body']
s1 = solve(integrate(x**3 + a, (x, 0, 2)) - 14, a); assert s1 == [5]                                # 일차방정식, 해 하나
assert integrate(x**3 + a, (x, 0, 2)) == 4 + 2*a
w1 = solve((x**3).subs(x, 2) + 2*a - 14, a)[0]; assert w1 == 3                                         # 적분하지 않고 대입 8+2a=14
chk(1, s1[0], [w1], 1)
print('ABLATION 1 정적분의 값 14: 필요(빼면 a가 정해지지 않음)')

# ===== 2번 =====
assert 'f(x)=x^3+ax+20' in IT[2]['body'] and 'x=-2' in IT[2]['body'] and '극대' in IT[2]['body'] and '극솟값' in IT[2]['body']
f2 = x**3 + a*x + 20
s2 = solve(diff(f2, x).subs(x, -2), a); assert s2 == [-12]
g2 = f2.subs(a, -12); cr = sorted(solve(diff(g2, x), x)); assert cr == [-2, 2]
assert diff(g2, x, 2).subs(x, -2) < 0 and diff(g2, x, 2).subs(x, 2) > 0                               # x=-2 극대(조건과 맞음), x=2 극소
val2 = g2.subs(x, 2); assert val2 == 4 and g2.subs(x, -2) == 36
chk(2, val2, [sp.Integer(2)], 1)                                                                      # 극소가 되는 x의 값
print('ABLATION 2 x=-2에서 극대: 필요(빼면 a가 정해지지 않음)')

# ===== 3번 =====
assert 'x=2t^2-12t' in IT[3]['body'] and '속도가 \\(0\\)' in IT[3]['body']
p3 = 2*t**2 - 12*t
s3 = solve(diff(p3, t), t); assert s3 == [3]                                                          # 속도가 0인 시각은 하나
w3a = [r for r in solve(p3, t) if r != 0]; w3b = solve(2*t - 12, t); assert w3a == [6] and w3b == [6]  # 위치 0인 시각 / 2를 곱하지 않은 미분
chk(3, s3[0], [w3a[0]], 1)
print('ABLATION 3 속도가 0: 필요(빼면 a가 정해지지 않음)')

# ===== 4번 =====
assert r'[-2,\ 0]' in IT[4]['body'] and 'f(x)=x^3+9x^2+15x+8' in IT[4]['body'] and 'M-m' in IT[4]['body']
f4 = x**3 + 9*x**2 + 15*x + 8
assert sp.expand(diff(f4, x) - 3*(x + 5)*(x + 1)) == 0
cin = [r for r in solve(diff(f4, x), x) if -2 <= r <= 0]; assert cin == [-1]                          # 구간 안의 정류점은 -1뿐(-5는 밖)
assert (f4.subs(x, -2), f4.subs(x, -1), f4.subs(x, 0)) == (6, 1, 8)
M = sp.maximum(f4, x, sp.Interval(-2, 0)); m = sp.minimum(f4, x, sp.Interval(-2, 0)); assert (M, m) == (8, 1)
val4 = M - m; assert val4 == 7
hab = f4.subs(x, -5) - f4.subs(x, -1); ends = abs(f4.subs(x, 0) - f4.subs(x, -2))
assert hab == 32 and ends == 2 and all(str(v) not in IT[4]['choices'] for v in (hab, ends))            # 구간을 버린 풀이·끝값만 견준 풀이는 선지에 없음
chk(4, val4, [M, M + m], 1)
print('ABLATION 4 닫힌구간 [-2, 0]: 필요(빼면 최댓값·최솟값이 없음, 구간을 [-5, 0]으로 바꾸면 %s)' % (sp.maximum(f4, x, sp.Interval(-5, 0)) - sp.minimum(f4, x, sp.Interval(-5, 0))))

# ===== 인쇄된 N제·앞 회차와 수치가 다름 =====
ND = '/home/user/Finale/output/N제'
if os.path.isdir(ND):
    nj = ''.join(open(f_, encoding='utf-8').read() for f_ in glob.glob(os.path.join(ND, '미적분1_기말_N제_0*.md')))
    def sec(k_):
        return ''.join(m_.group(0) for m_ in re.finditer(r'^## ' + k_ + r'\b.*?(?=^## |\Z)', nj, re.S | re.M))
    for k_, ss in (('I54', (r'(x^3+a)', r'=14\)')), ('D55', (r'x^3+ax+20',)), ('M47', (r'2t^2-12t',)), ('M4', (r'x^3+9x^2+15x', r'[-2,\ 0]'))):
        assert sec(k_) and all(s not in sec(k_) for s in ss), (k_, ss)
    print('N제 대조 OK(같은 키 절에 (x^3+a)·x^3+ax+20·2t^2-12t·x^3+9x^2+15x 없음)')
PD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for f_ in glob.glob(os.path.join(PD, '*', 'parts', 'p*.py')):
    if os.sep + '34회' + os.sep in f_: continue
    n2 = {}
    try: exec(open(f_, encoding='utf-8').read(), n2)
    except Exception: continue
    for q in n2.get('ITEMS', {}).values():
        if not isinstance(q, dict): continue
        b = str(q.get('body', ''))
        for s in (r'(x^3+a)\,dx=14', r'x^3+ax+20', r'x=2t^2-12t', r'x^3+9x^2+15x+8'):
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
    for s in (r'(x^3+a)', r'x^3+ax+20', r'2t^2-12t', r'x^3+9x^2+15x'):
        assert s not in b, (k_, s)
if 5 in oth:
    assert not ('x=-1' in oth[5] and 'x=-5' in oth[5]), '5번과 4번의 극점이 같음'
    assert not ('최댓값' in oth[5] and '닫힌구간' in oth[5]), '5번과 4번 겉 소재 겹침(닫힌구간 최대·최소)'
    assert '수직선' not in oth[5]
print('같은 회차 대조 OK(대조한 번호: %s)' % sorted(map(str, oth)))
print('ALL OK')
