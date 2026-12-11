# -*- coding: utf-8 -*-
# 17번 재출제 후보 K2 (M28 변형) 검증 · author='claude'
# 정답 · 전수 유일성(기호 + 격자) · sol 대조 · 선지 · 조건별 후보표 · 오답 경로 · 조건 빼 보기 · 우회로 여섯 · 원문 M28 재현
import os, sys, re, itertools
import sympy as sp
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p5_K2.py'), encoding='utf-8').read()
ns = {}
exec(SRC, ns)
IT = ns['ITEMS'][17]
R = sp.Rational
x, t, k, p, T, u = sp.symbols('x t k p T u', real=True)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


def ntan(f, px, py=0):
    """점 (px, py)에서 삼차곡선 y=f(x)에 그을 수 있는 접선의 개수 = 접점 방정식의 서로 다른 실근 수"""
    H = sp.expand(f.subs(x, t) + sp.diff(f, x).subs(x, t) * (px - t) - py)
    return len(set(sp.real_roots(sp.Poly(H, t))))


D0 = R(9, 2)                       # 두 영점 사이의 간격
MAXV, PA = R(27, 2), R(-1, 2)      # 본문: 극댓값, 둘째 점
ASK = R(3, 2)
fam = lambda kk, d=D0: (x - kk)**2 * (x - kk + d)

# ---------- 필드 · 형식
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'cand', 'cond'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'K2' and IT['key'] == 'M28' and IT['level'] == '최상' and IT['ans'] == 2, "cand K2 · key M28 · level 최상 · 정답 ②")
head = ''.join(l for l in SRC.splitlines(True)[:6] if l.startswith('#'))
check(not re.search(r'판별식|변곡|중근|11/2|frac\{11\}|k=|간격', head), '머리 주석에 풀이 없음')
full = IT['body'] + ' '.join(c for _, c in IT['cond'])
for w in ('실근', '만나', '교점', r'\int', '수직선', '|', '넓이', '최댓값', '최솟값', '오직', '합', '보기', '주기', '역함수', '모든'):
    check(w not in full, f"본문에 '{w}' 없음")
check(full.count('?') == 1 and '접선' in full, '질문 하나 · 소재 접선')
check(not re.search(r'\\\([^)]*[<>]', full), "수식 안 맨 '<' '>' 없음")

# ---------- (가): 극솟값 0, 극댓값 27/2 → f=(x-k)^2(x-k+9/2)
b, g_, d = sp.symbols('beta gamma d', real=True)
f0 = (x - b)**2 * (x - g_)
check(sp.factor(sp.diff(f0, x)) == sp.factor((x - b) * (3 * x - b - 2 * g_)), "f'=(x-β)(3x-β-2γ)")
xm = (b + 2 * g_) / 3
check(sp.simplify(f0.subs(x, xm) - R(4, 27) * (b - g_)**3) == 0, '다른 극값 = 4(β-γ)^3/27')
# 최고차항 1: γ<β이면 x=β가 극소(0), 다른 극값이 양수(극대). γ>β이면 x=β가 극대(0).
check(sp.diff(f0, x, 2).subs(x, b) == 2 * (b - g_), "f''(β)=2(β-γ): γ<β일 때만 x=β에서 극소")
dsol = sp.solve(sp.Eq(R(4, 27) * d**3, MAXV), d)
check([s for s in dsol if s.is_real] == [D0], f'4d^3/27=27/2 → d=9/2 ({dsol})')
fk = fam(k)
cr = sp.solve(sp.diff(fk, x), x)
check(set(cr) == {k, k - 3} and sp.simplify(fk.subs(x, k - 3)) == MAXV and fk.subs(x, k) == 0, '극대 x=k-3(27/2), 극소 x=k(0)')

# ---------- (2) 접점 방정식
Hgen = fk.subs(x, t) + sp.diff(fk, x).subs(x, t) * (p - t)
HT = sp.expand(Hgen.subs({t: T + k, p: k - u}))
Q = 2 * T**2 + (3 * u + R(9, 2)) * T + 9 * u
check(sp.expand(HT + T * Q) == 0, '접점 방정식 = -T{2T^2+(3u+9/2)T+9u}')
disc = sp.discriminant(Q, T)
check(sp.factor(disc - R(9, 4) * (2 * u - 1) * (2 * u - 9)) == 0, '판별식 = (9/4)(2u-1)(2u-9)')
check(Q.subs(T, 0) == 9 * u, '이차식이 T=0을 근으로 갖는 것은 u=0뿐')
check(sp.solve(Q.subs(u, R(1, 2)), T) == [R(-3, 2)] and sp.solve(Q.subs(u, R(9, 2)), T) == [R(-9, 2)], 'u=1/2 → T=-3/2(변곡점), u=9/2 → T=-9/2(단순 영점)')


def N(kk, pp, dd=D0):
    return ntan(fam(kk, dd), pp)


def Nu(uu):                         # 구조에서 읽은 개수
    if uu == 0 or uu == R(1, 2) or uu == R(9, 2): return 2
    return 1 if R(1, 2) < uu < R(9, 2) else 3


grid = [R(n, 12) for n in range(-96, 109)]
check(all(N(R(0), -uu) == Nu(uu) for uu in grid), f'개수 구조 2·1·3 격자 {len(grid)}점 직접 세기와 일치')

# ---------- 전수 유일성
cand_b = [kk for kk in grid if N(kk, 0) == 2]
check(cand_b == [0, R(1, 2), R(9, 2)], f'(나)만: k={cand_b}')
cand_c = [kk for kk in grid if N(kk, PA) == 1]
check(min(cand_c) == R(1, 12) and max(cand_c) == R(47, 12) and len(cand_c) == 47, '(다)만: 0<k<4 (격자 47점, 끝점 빠짐)')
both = [kk for kk in grid if N(kk, 0) == 2 and N(kk, PA) == 1]
check(both == [R(1, 2)], f'(나)·(다): k={both} 하나')
table = {str(kk): (N(kk, 0), N(kk, PA)) for kk in cand_b}
check([N(kk, PA) for kk in cand_b] == [2, 1, 3], f'후보 셋이 둘째 점에서 2·1·3개로 갈림 {table}')
fans = sp.expand(fam(R(1, 2)))
check(fans == sp.expand((x - R(1, 2))**2 * (x + 4)), 'f=(x-1/2)^2(x+4)')
ans = fans.subs(x, ASK)
check(ans == R(11, 2), f'f(3/2)={ans}')
# 일반 삼차식에서 다시 확인: x^3+a x^2+b x+c 로 놓고 조건을 수치로 검사
a_, b_, c_ = [sp.Poly(fans, x).all_coeffs()[i] for i in (1, 2, 3)]
crit = sp.solve(sp.diff(fans, x), x)
vals = sorted(fans.subs(x, c) for c in crit)
check(vals == [0, MAXV] and ntan(fans, 0) == 2 and ntan(fans, PA) == 1, f'정답 함수 직접 검사: 극값 {vals}, 접선 2개 · 1개')

# ---------- 선지
def val(c):
    m = re.fullmatch(r'\\dfrac\{(-?\d+)\}\{(\d+)\}', c)
    return R(int(m[1]), int(m[2])) if m else R(c)


ch = [val(c) for c in IT['choices']]
check(ch == sorted(ch) and len({ch[i + 1] - ch[i] for i in range(4)}) == 1, f'선지 오름차순 등차 {ch}')
check(ch[IT['ans'] - 1] == ans, '정답 ② = 11/2')
check(all(s in IT['sol'] for s in (r'\dfrac{4d^3}{27}', r'\dfrac94(2u-1)(2u-9)', r'0&lt;k&lt;4', r'\dfrac{11}{2}')), 'sol의 식 대조')

# ---------- 오답 경로
v0, v9 = fam(R(0)).subs(x, ASK), fam(D0).subs(x, ASK)
check(v0 == v9 == R(27, 2) and R(27, 2) == ch[3] and [val(w) for w in IT['wrongs']] == [R(27, 2)], '습관 후보 k=0 · k=9/2 → 27/2 = 선지 ④')
swap = [kk for kk in grid if N(kk, PA) == 2 and N(kk, 0) == 1]
check(swap == [4] and fam(R(4)).subs(x, ASK) == R(25, 2) and R(25, 2) not in ch, '두 점을 바꿔 읽으면 k=4, 25/2(선지 밖)')
fm = x * (x + D0)**2                                   # (가)를 거꾸로: 중근 쪽을 극대로
check(fm.subs(x, ASK) == 54 and 54 not in ch, '(가)를 거꾸로 읽은 값 54(선지 밖)')

# ---------- 조건 빼 보기 (ABLATION 17)
print('ABLATION 17')
# (가) 극댓값을 4로: 간격 3
d3 = R(3)
b3 = [kk for kk in grid if N(kk, 0, d3) == 2 and N(kk, PA, d3) == 1]
check(set(b3) == {0, R(1, 3)} and {fam(q, d3).subs(x, ASK) for q in b3} != {ans}, f'(가) 극댓값 4로 바꿈(간격 3): 조건에 맞는 k={b3}, 값 {[fam(q, d3).subs(x, ASK) for q in b3]} — 답이 둘이 되고 값도 달라짐')
# (가) 극솟값 0을 뺌: 극댓값 27/2만. f=(x-k)^2(x-k+3)+19/2 꼴에서 조건에 맞는 다른 함수
oth = []
for dd in (R(3), R(2), R(4), R(6), R(3, 2)):
    c0 = MAXV - R(4, 27) * dd**3                       # 극솟값(0이 아님), 극댓값은 27/2 그대로
    kk = dd / 9 - 3 * c0 / dd**2                       # 원점이 변곡점에서의 접선 위에 오는 자리
    fo = (x - kk)**2 * (x - kk + dd) + c0
    vv = sorted(fo.subs(x, c) for c in sp.solve(sp.diff(fo, x), x))
    if c0 != 0 and vv[1] == MAXV and ntan(fo, 0) == 2 and ntan(fo, PA) == 1 and fo.subs(x, ASK) != ans:
        oth.append((dd, c0, kk, fo.subs(x, ASK)))
check(len(oth) >= 1, f'(가) 극솟값 0을 뺌: 극댓값 27/2 · (나) · (다)에 맞는 다른 함수 {len(oth)}개(예 간격 {oth[0][0]}, 극솟값 {oth[0][1]}, f(3/2)={oth[0][3]}) → 정해지지 않음' if oth else '(가) 극솟값 0을 뺌: 다른 함수 못 찾음')
check(len(cand_c) > 1, '(나)를 뺌: 0<k<4, 정해지지 않음')
check({fam(kk).subs(x, ASK) for kk in cand_b} == {R(11, 2), R(27, 2)}, '(다)를 뺌: 값이 둘(11/2, 27/2)')
check([kk for kk in cand_b if N(kk, PA) == 2] == [0] and [kk for kk in cand_b if N(kk, PA) == 3] == [D0], '(다)의 개수 2 → k=0, 3 → k=9/2 (답 ④로 바뀜)')
check([kk for kk in cand_b if N(kk, -1) == 1] == [0, R(1, 2)], '(다)의 점을 (-1,0)으로: k=0도 맞아 답이 둘')
check([kk for kk in cand_b if N(kk, R(-1, 4)) == 1] == [R(1, 2)] and N(R(0), R(-1, 4)) == 3, '(다)의 점을 (-1/4,0)으로: 답은 같지만 k=0이 3개로 빠짐(경계 판단 사라짐)')
check([kk for kk in grid if N(kk, 1) == 2 and N(kk, PA) == 1] != [R(1, 2)], '(나)의 점을 (1,0)으로: 답이 달라짐')

# ---------- 우회로 여섯
print('우회로')
# ① 정수 짐작
first_int = min(kk for kk in cand_c if kk.q == 1)
g1 = fam(first_int).subs(x, ASK)
check(first_int == 1 and g1 == R(5, 4) and g1 != ans and g1 not in ch, f'① (다) 범위의 첫 정수 k=1 → {g1}: 정답도 선지도 아님')
check(R(1, 2).q != 1 and [kk for kk in cand_b if kk.q == 1] == [0], '① 정답 매개변수 1/2은 정수 아님, (나)의 정수 후보 k=0은 오답 ④')
# ② 범위 논법: 0<k<4에서 f(3/2)=g(3/2-k)의 범위
gk = fam(k).subs(x, ASK)
crk = [s for s in sp.solve(sp.diff(gk, k), k) if 0 < s < 4]
lo = min([gk.subs(k, s) for s in crk]); sup = max(gk.subs(k, 0), gk.subs(k, 4))
inr = [c for c in ch if lo <= c < sup]
check(lo == 0 and sup == R(27, 2) and len(inr) >= 2, f'② (다)만으로 0≤f(3/2)<27/2, 드는 선지 {inr} (둘 이상)')
# ③ 구간 끝 일치
special = {R(0), PA, R(1, 2), R(-4), R(1, 2) - 3, R(-1)}   # 조건의 점, 영점, 극점, 변곡점
check(ASK not in special, '③ 묻는 x=3/2은 조건의 점 · 영점 · 극점 · 변곡점이 아님')
# ④ 선지 소거
check(all(fam(kk).subs(x, ASK) in ch for kk in cand_b), '④ (나)만으로 남는 세 후보의 값이 모두 선지에 있음')
# ⑤ 선지 역대입
back = {}
for c in ch:
    rts = sp.real_roots(sp.Poly(sp.expand(gk - c), k))
    back[str(c)] = [(r if r.is_rational else sp.N(r, 4)) for r in set(rts)]
nrat = sum(1 for c in ch for r in set(sp.real_roots(sp.Poly(sp.expand(gk - c), k))) if r.is_rational)
check(all(len(v) >= 1 for v in back.values()) and nrat == 3, f'⑤ 선지 → k: 선지마다 삼차방정식, 유리수 k는 ②(1/2)와 ④(0, 9/2)뿐 {back}')
okc = [c for c in ch if any(r.is_rational and N(r, 0) == 2 and N(r, PA) == 1 for r in set(sp.real_roots(sp.Poly(sp.expand(gk - c), k))))]
check(okc == [ans], '⑤ 역대입해도 두 점의 개수 검사를 통과하는 것은 ②뿐(검사 자체가 정공의 핵심)')
# ⑥ 첫 갈래
check(v0 != ans and v9 != ans and v0 in ch, '⑥ 첫 갈래(k=0: x축이 원점에서 접함, k=9/2: 원점이 단순 영점)는 오답 ④')
# 묻는 자리: 두 습관 값이 같아지는 x
xs = sp.solve(sp.Eq(fam(R(0)), fam(D0)), x)
check(set(xs) == {0, ASK}, f'두 습관 후보의 값이 같은 자리 x={xs} (0은 조건의 점)')
# 두 값이 갈리는 자리에서는 정답 ② 등차 선지에 함께 못 넣음(유리수 자리 전수)
pp = sp.symbols('pp')
a1, a0, a9 = fam(R(1, 2)).subs(x, pp), fam(R(0)).subs(x, pp), fam(D0).subs(x, pp)
found = []
for n0, n9 in itertools.permutations((-1, 1, 2, 3), 2):
    for s in sp.solve(sp.Eq((a9 - a1) * n0, (a0 - a1) * n9), pp):
        if s.is_rational and ((a0 - a1) / n0).subs(pp, s) > 0 and a0.subs(pp, s) != a9.subs(pp, s):
            found.append(s)
check(found == [], '두 습관 값이 다르면서 정답 ②인 등차 선지에 함께 드는 유리수 자리는 없음')

# ---------- 원문 M28 재현
fo28 = x**3 - 6 * x**2 + 9 * x + 16
check(sp.factor(fo28) == (x + 1) * (x**2 - 7 * x + 16) and sp.discriminant(x**2 - 7 * x + 16, x) < 0, '원문 f=(x+1)(x^2-7x+16), 실근 -1 하나')
hz = sp.solve(sp.diff(fo28, x), x)
thr = sp.solve(sp.factor(fo28.subs(x, t) + sp.diff(fo28, x).subs(x, t) * (-1 - t)), t)
tot = sum(hz) + sum(thr)
check(set(hz) == {1, 3} and set(thr) == {-1, R(7, 2)} and tot == R(13, 2), f'원문 t=1, 3, -1, 7/2 → 합 {tot}')
o = F.I['M28']
check(val(o[1]['①②③④⑤'.index(o[2])]) == tot, f'원문 정답 {o[2]} 재현')
check('24009-0126' in o[3] and IT['src'] == o[3], '출처 일치')

# ---------- d_step (note의 셈)
dstep = R(17, 2) / 9
check(dstep >= R(78, 100) and R(7, 8) >= R(78, 100) and R(6, 7) >= R(78, 100), f'd_step 본 셈 {float(dstep):.2f}, 엄격 0.875 · 0.86 (0.78 이상)')
check('0.94' in IT['note'] and '단계 대응표' in IT['note'] and '우회로 여섯' in IT['note'] and '약점' in IT['note'], 'note: 대응표 · d_step · 우회로 · 약점')

print('ALL OK' if ok else 'SOME FAIL')
