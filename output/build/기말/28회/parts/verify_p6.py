# 28회 18번(외부 문항, 개포고 2023 14) 검증: 정답 함수의 조건 확인 + 수치 격자 유일성
import numpy as np, sympy as sp, json
E = json.load(open('/home/user/Finale/output/build/기말/외부문항/ext18.json'))['28']
def g_of(c, ts):
    # f(x)=x^4+c3x^3+c2x^2+c1x+c0, g(t)=최대근-최소근(f(x)=f(t))
    out = []
    for t in ts:
        ft = np.polyval(c, t); r = np.roots(np.array(c) - np.array([0, 0, 0, 0, ft]))
        re = r[np.abs(r.imag) < 1e-6].real
        out.append(re.max() - re.min() if len(re) else 0.0)
    return np.array(out)
def check(c, eps=1e-9):
    ts = np.linspace(-6, 12, 3601)
    g = g_of(c, ts); g1 = g_of(c, [1.0])[0]
    if g.min() < g1 - 1e-6 or g1 > 1e-3: return False                  # (가)
    gl, gr = g_of(c, [3 - eps, 3 + eps])
    if abs(abs(gl - gr) - 2) > 1e-2: return False                       # (나)
    for i in range(1, len(ts) - 1):                                     # (다)
        if g[i] > g[i-1] + 1e-9 and g[i] > g[i+1] + 1e-9 and ts[i] <= 3: return False
    return True
x = sp.symbols('x'); f0 = sp.expand(x*(x-3)*(x-5)**2)
c0 = [float(v) for v in sp.Poly(f0, x).all_coeffs()]
assert abs(float(sp.minimum(f0, x)) + 32) < 1e-9, '최솟값 -32'
assert check(c0), '정답 함수가 조건 불만족'
# 격자: f'=4(x-1)(x-p)(x-q), f(1)=-32 (최솟값 -32·(가)에서 전역 최소점이 1)
hits = []
for p in np.arange(-6, 12.01, 0.25):
    for q in np.arange(p, 12.01, 0.25):
        P = sp.Poly(sp.integrate(4*(x-1)*(x-p)*(x-q), x), x)
        c = [float(v) for v in P.all_coeffs()]; c[-1] = -32 - np.polyval(c[:-1] + [0.0], 1.0)
        if np.polyval(c, np.linspace(-10, 15, 2001)).min() < -32 - 1e-6: continue
        if check(c): hits.append((p, q))
assert hits and all(abs(min(h) - 3.75) < 0.01 and abs(max(h) - 5) < 0.01 for h in hits), f'격자 해: {hits}'
val = f0.subs(x, 6)
ch = [sp.sympify(s.replace('\\(', '').replace('\\)', '')) for s in E['choices']]
assert ch[E['ans_no'] - 1] == val and ch.count(val) == 1
print('격자 해', hits); print('ALL OK')
