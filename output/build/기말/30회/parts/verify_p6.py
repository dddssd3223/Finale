# 30회 18번(외부 문항, 영동고 15번) 검증: 로더 ans == ext18 ans_no, 격자 전수로 (a,b) 유일, h(t) 정의대로 수치 계산 = 풀이 공식, f(4)+g(4)+h(4) = 정답 선지
import json, os, itertools
import numpy as np, sympy as sp
E = json.load(open('/home/user/Finale/output/build/기말/외부문항/ext18.json'))['30']
# (1) 로더(parts/p6.py)로 읽은 18번 ans
ns = {'_P': os.path.join(os.getcwd(), 'parts')}
exec(open(os.path.join(ns['_P'], 'p6.py'), encoding='utf-8').read(), ns)
assert ns['ITEMS'][18]['ans'] == E['ans_no'], (ns['ITEMS'][18]['ans'], E['ans_no'])

# f(x)=3(x-a)(x-b): 최고차항 3, (가) f(a)=0 이므로 a는 f의 근, b는 다른 근(중근이면 b=a), a<2
X = np.linspace(-16, 16, 2 * 40000 + 1)          # x=0 포함 대칭 격자
def gpoly(a, b):
    f = 3 * np.poly1d([1, -a]) * np.poly1d([1, -b])
    F = f.integ(); return f, F - F(a)
def h_num(a, b, t):
    # 정의대로: G(x)=g(|x|+t) 를 격자에서 계산, 증감 부호가 바뀌는 점(극점) 개수
    _, g = gpoly(a, b)
    d = np.diff(g(np.abs(X) + t)); s = np.sign(d); s = s[s != 0]
    return int(np.count_nonzero(s[1:] != s[:-1]))
def h_formula(a, b, t):
    # 풀이: h(t)=1+2·#{부호 바뀌는 근 r>t}, a=b이면 h≡1
    roots = [] if a == b else [a, b]
    return 1 + 2 * sum(r > t for r in roots)

# (3) h 수치 = 공식 (여러 (a,b,t))
for a, b in [(1, 3), (-2, 5), (0.5, 0.5), (1.5, -1), (-3, 1.25)]:
    for t in [-4, -1.3, 0.2, 0.9, 1.1, 2.7, 3.4, 6]:
        if t in (a, b): continue
        assert h_num(a, b, t) == h_formula(a, b, t), (a, b, t, h_num(a, b, t))
for t in [-0.7, 0.99, 1.01, 2.0, 2.99, 3.01, 4, 7]:
    assert h_num(1, 3, t) == (5 if t < 1 else 3 if t < 3 else 1), t   # 풀이 검산값 5/3/1
assert h_num(1, 3, 4) == 1 and h_num(1, 3, 1) == 3 and h_num(1, 3, 3) == 1

# (2) 격자 전수: a<2 (0.25 간격), b 임의(0.25 간격), (나)를 h_num 으로 직접 판정
eps = 0.01
sols = []
grid = [k / 4 for k in range(-24, 33)]
for a in [v for v in grid if v < 2]:
    for b in grid:
        if h_num(a, b, 1 - eps) != h_num(a, b, 1 + eps) and h_num(a, b, 3 - eps) != h_num(a, b, 3 + eps):
            sols.append((a, b))
assert sols == [(1.0, 3.0)], sols

# (2') 일반 논증 보조(sympy): 공식상 h는 부호 바뀌는 근에서만 점프 → {a,b}={1,3}, a<2 → a=1,b=3
cand = [(av, bv) for av, bv in itertools.permutations([1, 3]) if av < 2]
assert cand == [(1, 3)]

# (4) f(4)+g(4)+h(4)
x = sp.symbols('x')
f = 3 * (x - 1) * (x - 3)
f4 = f.subs(x, 4); g4 = sp.integrate(f, (x, 1, 4)); h4 = h_num(1, 3, 4)
assert (f4, g4, h4) == (9, 0, 1)
val = int(f4 + g4 + h4)
ch = [int(c.strip('\\()')) for c in E['choices']]
assert val == 10 and ch[E['ans_no'] - 1] == val and ch.count(val) == 1 and str(val) == E['answer']
print('해 (a,b) =', sols, ' f(4),g(4),h(4) =', (f4, g4, h4), ' 값 =', val)
print('ALL OK')
