# -*- coding: utf-8 -*-
# p1.py (37회 1–4번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성 · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기 · 소재 글자 · N제·앞 회차 수치와 다름 · 같은 회차 대조
import os, re, glob
import sympy as sp
from sympy import symbols, diff, integrate, solve, Rational
x, t, a, C = symbols('x t a C', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
with open(os.path.join(HERE, 'p1.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {1: 2, 2: 4, 3: 3, 4: 5}            # 분담표 ② ④ ③ ⑤
KEY = {1: ('I51', 'I51 후보_순위 2'), 2: ('M18', 'M18 후보_순위 1'), 3: ('I53', 'I53 후보_순위 1'), 4: ('I49', 'I49 후보_순위 5')}
assert sorted(IT) == [1, 2, 3, 4]

def val(c):
    c = re.sub(r'\s', '', str(c))
    m = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    if m: return Rational(int(m[2]), int(m[3])) * (-1 if m[1] else 1)
    return sp.Integer(int(c))

for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐') and it['precedent'] and it['level'] == '하'
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'cond' not in it and 'class="fig"' not in it['body']
    txt = it['body']
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '합은', '속한', '그림', '모든 값', '중근', '실근', '교점',
                '주기', '|', '절댓값', '접선', '접', '부등식', '\\lim', '미분가능', '극', '거리', '최솟값', '최댓값', '개수', '불연속', '\\circ'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                          # 이동 꼴 없음
    assert 'f(f(' not in txt and 'g(t' not in txt and 'h(t' not in txt, no                         # 18번 합성·17번 개수 함수 없음
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
full = {n: IT[n]['body'] for n in IT}
assert [n for n in IT if '\\int' in full[n]] == [1, 3]
assert [n for n in IT if '수직선' in full[n] or '속도' in full[n]] == [2]
assert [n for n in IT if '넓이' in full[n] or '둘러싸인' in full[n]] == []
assert [n for n in IT if '부정적분' in full[n]] == [] and "f'(x)" in full[4]

def body_nums(no):
    b = re.sub(r'\^\{?-?\d+\}?', '', full[no])              # 지수는 빼고 본문에 쓰인 수
    return {sp.Integer(n) for n in re.findall(r'\d+', b)}

def chk(no, v, wrongs, step):
    ch = [val(c_) for c_ in IT[no]['choices']]
    ws = [val(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(v) == ch[IT[no]['ans'] - 1] and len(d) == 1 and dd == step
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != v for w in ws)
            and abs(sp.nsimplify(v)) not in body_nums(no))
    print(f'{no}번: 계산 = 선지 위치 {IT[no]["ans"]} 일치, 공차 {dd}, 오답 근거 {len(ws)}개 {"OK" if good else "FAIL"}')
    assert good

# ===== 원문 풀이 =====
ao = [r for r in solve(integrate(3*x**2 - 4, (x, 0, a)), a) if r > 0]; assert ao == [2]              # I51
po = t**3 - 2*t**2 - 3*t
to = [r for r in solve(po, t) if r > 0]; assert to == [3] and diff(po, t).subs(t, 3) == 12           # M18
assert diff(3*x**3 + 2*x, x).subs(x, 1) == 11                                                       # I53
fo = integrate(6*x**2 + 5, x) + 3; assert fo.subs(x, 0) == 3 and fo.subs(x, 1) == 10            # I49
print('원문 풀이 OK (I51·M18·I53·I49)')

# ===== 1번 =====
assert r'\int_0^a(6x^2-12x)\,dx=0' in IT[1]['body'] and r'양수 \(a\)의 값은?' in IT[1]['body']
g1 = 6*x**2 - 12*x
e1 = integrate(g1, (x, 0, a)); assert sp.factor(e1) == 2*a**2*(a - 3)
s1 = [r for r in solve(e1, a) if r > 0]; assert len(s1) == 1                    # 양수인 값은 하나
w1 = [r for r in solve(g1.subs(x, a), a) if r > 0]; assert len(w1) == 1         # 적분하지 않고 피적분함수 = 0
assert w1[0] == ao[0]                                                           # 원문 답과 같은 값
chk(1, s1[0], [w1[0]], 1)
print('ABLATION 1 양수: 필요(빼면 a=0도 됨) / 정적분이 0: 필요(빼면 a가 정해지지 않음)')

# ===== 2번 =====
assert 'x(t)=t^3-3t^2-4t' in IT[2]['body'] and r'(t\ge0)' in IT[2]['body'] and '다시 원점을 지나는 순간' in IT[2]['body'] and '속도는?' in IT[2]['body']
p2 = t**3 - 3*t**2 - 4*t
assert sp.factor(p2) == t*(t - 4)*(t + 1) and p2.subs(t, 0) == 0
t2 = [r for r in solve(p2, t) if r > 0]; assert t2 == [4]                       # 출발 후 원점에 오는 시각은 하나
v2 = diff(p2, t); assert v2.subs(t, 4) != 0                                     # 그 순간 속도가 0이 아님(원점을 지남)
val2 = v2.subs(t, 4)
w2 = v2.subs(t, -1)                                                             # 음수 근을 넣음
assert '12' not in IT[2]['choices']                                             # 원문 답은 선지에 없음
assert sp.expand(p2.subs(t, -t) + po) != 0 and sp.expand(p2.subs(t, -t) - po) != 0   # 원문 식의 거울상이 아님
for q_ in (t**3 + t**2 - 12*t, t**3 - t**2 - 2*t, t**3 - t**2 - 6*t):          # 9회 3번·30회 2번·견본2 3번
    assert sp.expand(p2 - q_) != 0 and sp.expand(p2.subs(t, -t) + q_) != 0   # 같은 식도, 거울상도 아님
    r_ = [r for r in solve(q_, t) if r > 0]; assert r_ != t2 and diff(q_, t).subs(t, r_[0]) != val2   # 시각·속도도 다름
assert sp.Poly(p2 - (t**3 - t**2 - 2*t), t).length() == 2 and sp.Poly(p2.subs(t, -t) + (t**3 - t**2 - 2*t), t).length() == 2   # 30회 식·그 거울상과 계수 두 곳이 다름
chk(2, val2, [w2], 5)
print('ABLATION 2 다시 원점을 지나는 순간: 필요(빼면 시각이 정해지지 않음) / t≥0: 필요(빼면 t=-1도 후보)')

# ===== 3번 =====
assert r'\int_0^x f(t)\,dt=2x^3+3x' in IT[3]['body'] and r'\(f(1)\)의 값은?' in IT[3]['body'] and '모든 실수' in IT[3]['body']
R3 = 2*x**3 + 3*x; assert R3.subs(x, 0) == 0                                # x=0에서 양변이 0(모순 없음)
f3 = diff(R3, x); assert integrate(f3, (x, 0, x)) == R3                     # 되짚기
val3 = f3.subs(x, 1)
chk(3, val3, [R3.subs(x, 1), 11], 2)                                        # 오답: 미분하지 않고 대입 / 원문 답
print('ABLATION 3: 조건 없음(등식이 전부)')

# ===== 4번 =====
assert "f'(x)=6x^2+2ax" in IT[4]['body'] and 'f(1)=1' in IT[4]['body'] and 'f(2)=3' in IT[4]['body'] and r'\(f(3)\)의 값은?' in IT[4]['body']
f4 = integrate(6*x**2 + 2*a*x, x) + C
E4 = [f4.subs(x, 1) - 1, f4.subs(x, 2) - 3]
s4 = solve(E4, [a, C], dict=True); assert len(s4) == 1                                        # a, C가 하나로 정해짐
f4s = f4.subs(s4[0]); assert f4s.subs(x, 1) == 1 and f4s.subs(x, 2) == 3
val4 = f4s.subs(x, 3)
w4 = val4 - s4[0][C]                                                                          # f(3)에서 적분상수 누락
assert val4 != 10                                                                             # 원문 답과 다름
chk(4, val4, [w4], 1)
for drop, nm in ((0, 'f(1)=1'), (1, 'f(2)=3')):
    eqs = list(E4); eqs.pop(drop)
    assert f4.subs(solve(eqs, [a, C], dict=True)[0]).subs(x, 3).free_symbols
    print(f'ABLATION 4 {nm}: 필요(빼면 값이 정해지지 않음)')

# ===== 인쇄된 N제·앞 회차와 수치가 다름 =====
SS = {'I51': (r'6x^2-12x',), 'M18': (r't^3-3t^2-4t',), 'I53': (r'dt=2x^3+3x',), 'I49': (r"f'(x)=6x^2+2ax\)이고 \(f(1)=1",)}
ND = '/home/user/Finale/output/N제'
if os.path.isdir(ND):
    nj = ''.join(open(f_, encoding='utf-8').read() for f_ in glob.glob(os.path.join(ND, '미적분1_기말_N제_0*.md')))
    def sec(k_):
        return ''.join(m_.group(0) for m_ in re.finditer(r'^## ' + k_ + r'\b.*?(?=^## |\Z)', nj, re.S | re.M))
    for k_, ss in SS.items():
        assert sec(k_) and all(s not in sec(k_) for s in ss), (k_, ss)
    print('N제 대조 OK(같은 키 절에 같은 식 없음)')
FULLS = [r'(6x^2-12x)\,dx=0', r't^3-3t^2-4t', r'dt=2x^3+3x', r"f'(x)=6x^2+2ax\)이고 \(f(1)=1"]
PD = os.path.dirname(os.path.dirname(HERE))
for f_ in glob.glob(os.path.join(PD, '*', 'parts', 'p*.py')):
    if os.sep + '37회' + os.sep in f_: continue
    n2 = {'_P': os.path.dirname(f_)}
    try: exec(open(f_, encoding='utf-8').read(), n2)
    except Exception: continue
    for q in list(n2.get('ITEMS', {}).values()) + list(n2.get('SITEMS', {}).values()):
        if not isinstance(q, dict): continue
        b = str(q.get('body', ''))
        for s in FULLS:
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
    for s in FULLS:
        assert s not in b, (k_, s)
SOJE = {w: sorted(str(k_) for k_, b in oth.items() if w in b) for w in ('수직선',)}
for w, ks in SOJE.items():
    assert len(ks) <= 1, (w, ks)                                                                      # 본문 글자 소재는 회차 2개까지(1–4번에 하나씩 있음)
    assert not set(ks) & {'5'}, (w, ks)                                                               # 이웃 5번에 없음
print('소재 글자가 있는 다른 번호:', SOJE)
if 5 in oth:
    assert '부정적분' not in oth[5] and '넓이' not in oth[5] and '수직선' not in oth[5]
print('같은 회차 대조 OK(대조한 번호: %s)' % sorted(map(str, oth)))
print('ALL OK')
