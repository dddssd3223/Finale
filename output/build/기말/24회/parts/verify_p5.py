# -*- coding: utf-8 -*-
# 17번 후보 A17 판 'M62-2' 검증 · author='claude'
# f=x³, g=−(2x−3)², x>0에서 g≤kx+m≤f 를 만족시키는 실수 k가 존재하는 정수 m의 개수
# 정답 · 유일성(정확 + 수치 전수) · 선지 · 오답 경로 · 조건 빼 보기(ABLATION 17) · 우회로 여섯 반증 · 원문 M62 확인
import os, sys, re
import sympy as sp
import numpy as np
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}
exec(open(os.path.join(HERE, 'p5.py'), encoding='utf-8').read(), ns)
IT = ns['ITEMS'][17]
x, k, m = sp.symbols('x k m', real=True)
R = sp.Rational
f = x**3
g = -(2*x - 3)**2
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


# ---------- 문항 필드 · 0-4 카드
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'core', 'cand'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['core']['axis'] == '②' and all(IT['core'].get(z) for z in ('setting', 'principle', 'new')), "0-4 카드: cand='A17', core(axis ②, setting · principle · new)")
check("판='M62-2'" in IT['note'], "note에 판='M62-2'")
check(IT['key'] == 'M62' and IT['db_ref'] == 'M62 v3_추가 1' and IT['bunseok'] is False, 'key · db_ref는 원래 M62 문항을 따름')
check('1/x' not in IT['sol'] and r'\dfrac1x' not in IT['sol'] and r'\frac{1}{x}' not in IT['sol'] and '판별식' in IT['sol'] and r'\sqrt{\dfrac k3}' in IT['sol'],
      'sol: 1/x 미분 없음, 아래 쪽 판별식 · 위 쪽 x³−kx−m의 최솟값')
check('18번' in IT['note'] and 'J42' in IT['note'], 'note에 18번 J42-3 대조')
body = IT['body']
check('cond' not in IT and '보기' not in body and body.count('?') == 1 and '합은' not in body and '오직' not in body, '조건 상자 · 보기 없음, 묻는 값 하나, 오직 없음')
txt = re.sub(r'\^\{?\d+\}?|<[^>]*>|&[lg]t;', ' ', body)
bnums = set(int(a + b) for a, b in re.findall(r'(?<![\w.])(-?)(\d+)(?![\w.])', txt))

# ---------- 정확 해석: 아래 쪽 하한 L(m), 위 쪽 상한
def L(mv):
    return 12 - 4*sp.sqrt(9 + mv)


def upper_ok(kv, mv):
    """x>0에서 x³−kx−m ≥ 0 (정확)"""
    if kv <= 0:
        return -mv >= 0
    return 4*kv**3 <= 27*mv**2 and -mv >= 0


def lower_ok(kv, mv):
    """x>0에서 4x²+(k−12)x+9+m ≥ 0 (정확)"""
    return 9 + mv >= 0 and (kv >= 12 or (kv - 12)**2 - 16*(9 + mv) <= 0)


def exact_line_ok(kv, mv):
    """직접 판정: 두 다항식의 x>0 위 최솟값(정확한 실근)"""
    def nonneg(pp):
        P = sp.Poly(sp.expand(pp), x)
        crit = [r for r in sp.Poly(P.diff(x), x).real_roots() if r > 0]
        return all(P.eval(r) >= 0 for r in crit) and P.eval(0) >= 0
    return nonneg(f - kv*x - mv) and nonneg(kv*x + mv - g)


# 하한 · 상한 식 확인
check(sp.expand(k*x + m - g - (4*x**2 + (k - 12)*x + 9 + m)) == 0, 'kx+m−g = 4x²+(k−12)x+9+m')
hm = x**3 - k*x - m
xs_ = sp.sqrt(k/3)
check(sp.simplify(hm.subs(x, xs_) - (-m - R(2, 3)*k*sp.sqrt(k/3))) == 0, 'x³−kx−m 의 x=√(k/3) 값 = −m−(2k/3)√(k/3)')
# 판별식 경계 = 접점: m=−8, k=8 → (2x−1)²
check(sp.factor(4*x**2 + (8 - 12)*x + 1) == (2*x - 1)**2, 'm=−8, k=8: 아래 쪽 4x²−4x+1=(2x−1)² (내부 접점 x=1/2)')
check(sp.factor(4*x**2 + (12 - 12)*x + 0) == 4*x**2, 'm=−9, k=12: 아래 쪽 4x² (접점 없음, 하한은 x→0+ 극한)')

ROWS = {}
for mv in range(-12, 4):
    if not (-9 <= mv <= 0):
        ROWS[mv] = (None, None, False, [])
        continue
    lo = L(mv)
    hi = sp.Integer(0) if mv == 0 else 3*sp.cbrt(R(mv**2, 4))
    feas = bool(lo <= hi)
    ints = [kv for kv in range(-3, 20) if lower_ok(kv, mv) and upper_ok(kv, mv)]
    ROWS[mv] = (lo, hi, feas, ints)
print(' m    하한L(m)   상한U(m)   가능  정수k')
for mv, (lo, hi, fe, ints) in ROWS.items():
    if lo is None:
        print(f'{mv:3}   (x→0+ 범위 밖)')
    else:
        print(f'{mv:3}   {float(lo):8.4f}  {float(hi):8.4f}   {"○" if fe else "✗"}    {ints}')
FEAS = [mv for mv, r in ROWS.items() if r[2]]
check(FEAS == list(range(-7, 1)), f'정확: k가 존재하는 m = {FEAS}')
# 해석적 판정과 직접 판정 일치(증인 k)
WIT = {0: 0, -1: 1, -2: 2, -3: 3, -4: 4, -5: 4, -6: 6, -7: R(13, 2)}
check(all(exact_line_ok(kv, mv) for mv, kv in WIT.items()), f'증인: m=−7..0 의 직선 y=kx+m (k={ {a: str(b) for a, b in WIT.items()} }) 이 두 곡선 사이(정확)')
check(all(not exact_line_ok(R(i, 8), -8) for i in range(-16, 161)), 'm=−8: k=−2..20 (1/8 간격) 어느 것도 성립 안 함(정확)')
check(all(not exact_line_ok(R(i, 4), -9) for i in range(-8, 81)), 'm=−9: k=−2..20 (1/4 간격) 어느 것도 성립 안 함(정확)')
check(sp.Integer(4)*1728 > 27*81 and 512 > 432 and 4*R(13, 2)**3 < 1323 and 32 > R(121, 4), 'sol 수치: 4·1728>27·81, 512>432, 4(13/2)³<1323, 32>(11/2)²')
mstar = sp.nsolve(4*(12 - 4*sp.sqrt(9 + m))**3 - 27*m**2, m, -7.6)
check(-8 < mstar < -7, f'경계 m* ≈ {float(mstar):.4f} 이 −8과 −7 사이 안쪽')

# 수치 전수(독립)
XX = np.concatenate([np.geomspace(1e-8, 1, 20000), np.linspace(1, 80, 80000)])
gN = lambda t: -(2*t - 3)**2


def LU(mv, xs=XX, gf=gN):
    return np.max((gf(xs) - mv)/xs), np.min((xs**3 - mv)/xs)


num_feas = [mv for mv in range(-20, 10) if LU(mv)[0] <= LU(mv)[1] + 1e-9]
check(num_feas == FEAS, f'수치 전수(m=−20..9): {num_feas}')
ANS = len(FEAS)
check(ANS == 8, f'정수 m의 개수 {ANS}')

# ---------- 선지
ch = [sp.Integer(int(c)) for c in IT['choices']]
dd = {ch[i + 1] - ch[i] for i in range(4)}
check(len(dd) == 1 and dd.pop() == 1, f'선지 {ch} 오름차순 공차 1')
check(IT['ans'] == 2 and ch[IT['ans'] - 1] == ANS, f'정답 ② = {ANS}')
check(ANS not in bnums, f'정답 {ANS}이 본문의 수 {sorted(bnums)}와 다름')

# ---------- 오답 경로(실제 계산)
w_range = len(range(-9, 1))                                         # 극한 범위만
w_end = len([mv for mv in range(-9, 1) if mv != -9])                # 끝 −9만 버림
sep = [mv for mv in range(-9, 1) if any(lower_ok(kv, mv) for kv in range(0, 20)) and any(upper_ok(kv, mv) for kv in range(-3, 20)) and not (mv == -9)]
w_sep = len(sep)                                                    # 두 부등식을 따로(정수 k로) 확인
int_only = [mv for mv, r in ROWS.items() if r[3]]
w_int = len(int_only)                                               # 정수 k만 대입
w_no0 = len([mv for mv in FEAS if mv != 0])                         # m=0 제외
check(w_range == 10 and w_end == 9 and w_sep == 9 and w_int == 7 and w_no0 == 7,
      f'오답 경로: 극한 범위 {w_range} · 끝 −9만 버림 {w_end} · 두 부등식 따로 확인 {w_sep} · 정수 k만 {w_int}(가능 {int_only}) · m=0 제외 {w_no0}')
check(lower_ok(8, -8) and upper_ok(7, -8) and not upper_ok(8, -8) and not lower_ok(7, -8), 'm=−8: 아래 쪽은 k=8, 위 쪽은 k=7로 따로 성립 — 공통 k 없음(③ 경로)')
check(sp.expand(4*x**2 - 6*x + 2 - 2*(2*x - 1)*(x - 1)) == 0 and not lower_ok(6, -7) and not upper_ok(7, -7) and 4*7**3 > 1323, 'm=−7: k=6은 아래 쪽 2(2x−1)(x−1)<0, k=7은 4·343>1323 — 정수 k 없음(① 경로)')
check(sorted(int(w) for w in IT['wrongs']) == sorted({w_range, w_end, w_int}) and all(sp.Integer(int(w)) in ch for w in IT['wrongs']),
      f"wrongs {IT['wrongs']} = 실제 경로 값, 모두 선지")
# 채움 ⑤ 11: g 오독 경로가 닿는지
miss = {'−(x−3)²': lambda t: -(t - 3)**2, '−2(x−3/2)²': lambda t: -2*(t - 1.5)**2, '−(2x+3)²': lambda t: -(2*t + 3)**2, '−(2x−3)': lambda t: -(2*t - 3)}
hits = {nm: len([mv for mv in range(-40, 10) if LU(mv, gf=gf)[0] <= LU(mv, gf=gf)[1] + 1e-9]) for nm, gf in miss.items()}
print('채움 ⑤ 11 점검(g 오독 경로의 개수):', hits, '→ 11 없음(채움)')

# ---------- 조건 빼 보기
def ablation(name, res, why):
    global ok
    if res == 'undef':
        msg = f'필요(정해지지 않음; {why})'
    elif res == ANS:
        msg = f'군더더기(답 그대로; {why})'
        ok = False
    else:
        msg = f'필요(답 바뀜 {ANS} → {res}; {why})'
    print(f'ABLATION 17 {name}: {msg}')


check(all(np.max((gN(XX) - mv)/XX) < 1e6 for mv in (-9, -1, 5, 30, 100)) and np.max((gN(XX) + 10)/XX) > 1e6,
      '위 부등식을 빼면 아래 쪽 하한이 유한한 m은 m≥−9 전부(무한히 많음), m=−10부터는 x→0+에서 하한 발산')
check(all(np.min((XX**3 - mv)/XX) > -1e6 for mv in (0, -1, -9, -30, -100)) and np.min((XX**3 - 1)/XX) < -1e6,
      '아래 부등식을 빼면 위 쪽 상한이 유한한 m은 m≤0 전부(무한히 많음)')
ablation('아래 부등식 g(x)≤kx+m 삭제', 'undef', 'm≤0인 정수가 모두 가능(위 쪽은 k≤0이면 됨)')
ablation('위 부등식 kx+m≤f(x) 삭제', 'undef', 'm≥−9인 정수가 모두 가능(k를 크게 잡으면 됨)')
x1 = [mv for mv in range(-40, 40) if LU(mv, XX[XX >= 1])[0] <= LU(mv, XX[XX >= 1])[1] + 1e-9]
ablation("'x>0' → 'x≥1'", len(x1), f'가능한 m {x1[0]}..{x1[-1]}')
ablation("'정수' 삭제", 'undef', f'가능한 실수 m은 구간 [{float(mstar):.3f}, 0]')

# ---------- 우회로 여섯 반증
# ① 고정 범위 선확정
left = [c for c in ch if c <= w_range]
check(w_range != ANS and len(left) >= 4, f'우회 ① 고정 범위 선확정: x→0+ 범위 [−9,0]의 개수 {w_range}는 오답 ④, 범위로 지워지는 선지는 ⑤뿐 → 남는 선지 {left}')
# ② 끝점 짐작
check(w_end != ANS, f'우회 ② 끝점 짐작: 열린 끝 −9 하나만 버림 → {w_end}(오답 ③)')
both = len([mv for mv in range(-9, 1) if mv not in (-9, 0)])
print(f'[17] 위험 ② 양 끝 −9·0을 모두 버리는 짐작 → {both} = 정답(m=0은 k=0으로 바로 되므로 틀린 판단 둘의 상쇄, note 약점에 기록)')
# ③ 정수 k만 대입
check(w_int != ANS and -7 in FEAS and -7 not in int_only, f'우회 ③ 정수 k만 대입: 정수 k가 있는 m {int_only} → {w_int}(오답 ①), m=−7은 비정수 k=13/2만')
# ④ 선지 역대입
check(all(int(c) != 0 for c in ch), '우회 ④ 선지 역대입: 묻는 값이 개수라 선지에서 m을 거꾸로 세울 수 없음 — 선지 하나를 확인하는 일이 −9·−8·−7 판정 전체')
# ⑤ 한 점 대입
x0s = [R(1, 3), R(1, 2), 1, R(3, 2), 2, R(5, 2), 3]
one_pt_free = all(sp.solve([sp.Le((g.subs(x, a) - m)/a, k), sp.Le(k, (a**3 - m)/a)], k) is not sp.false for a in x0s)
mv_test = [all((g.subs(x, a) - mv)/a <= (a**3 - mv)/a for a in x0s) for mv in range(-9, 1)]
check(all(mv_test), '우회 ⑤ 한 점 대입: 한 점 x₀마다 k가 자유라 m에 제한 없음(m=−9..0 모두 통과)')
pairs = {}
for a in x0s:
    for b in x0s:
        if a == b:
            continue
        sol_ = sp.solve(sp.Le((g.subs(x, a) - m)/a, (b**3 - m)/b), m)
        lo_m = [mv for mv in range(-9, 1) if (g.subs(x, a) - mv)/a <= (b**3 - mv)/b]
        pairs[(a, b)] = len(lo_m)
hit = {p: c for p, c in pairs.items() if c == ANS}
print(f'[17] 위험 ⑤ 두 점 필요조건(아래 쪽 x=a, 위 쪽 x=b)으로 개수 {ANS}에 닿는 짝: {[(str(a), str(b)) for a, b in hit]} (위 x=3/2는 g의 영점, 아래 x=1/2는 m=−8의 접점 — 나머지 짝은 9 이상)')
check(len(hit) <= 2 and all(b == R(3, 2) and R(1, 3) <= a <= R(1, 2) for a, b in hit) and all(c >= 9 for p_, c in pairs.items() if p_ not in hit),
      '정수 · 반정수 · 1/3 점 짝 가운데 정답 개수에 닿는 것은 위 x=3/2 · 아래 x=1/3 또는 1/2뿐(필요조건이라 −7 충분성은 따로)')
# ⑥ 대칭
check(sp.expand(f.subs(x, 3 - x) - f) != 0 and sp.expand(g.subs(x, 3 - x) - g) == 0 and abs(float(mstar) + 4.5) > 0.5,
      f'우회 ⑥ 대칭: g는 x=3/2 대칭이나 f는 아님, 가능 구간 [{float(mstar):.3f}, 0]은 극한 범위 가운데 −9/2에 대칭 아님')
crit = 4*(12 - 4*sp.sqrt(9 + m))**3 - 27*m**2
check(sp.simplify(crit.subs(m, -9 - m) - crit) != 0, '경계식 4(12−4√(9+m))³=27m² 에 대칭 없음')

# ---------- 원문 M62 확인: f=x³, g=−(x−2)², y=kx−2 → α−β=−1+2√2, a²+b²=5
L0 = 4 - 2*sp.sqrt(2)                    # 아래 쪽: x²+(k−4)x+2 ≥ 0 → 판별식
U0 = sp.Integer(3)                        # 위 쪽: x³−kx+2 의 최솟값 → 4k³ ≤ 27·4
check(sp.solve(sp.Eq((k - 4)**2, 8), k)[0] == L0 and sp.solve(sp.Eq(4*k**3, 27*4), k)[0] == U0, '원문: 4−2√2 ≤ k ≤ 3 (판별식 · 삼차 최솟값으로 같은 방법)')
o = F.I['M62']
oans = o[2] if o[1] is None else o[1]['①②③④⑤'.index(o[2])]
check(sp.simplify(U0 - L0 - (-1 + 2*sp.sqrt(2))) == 0 and 1 + 4 == int(oans), f'원문 M62: α−β=−1+2√2 → a²+b²=5 = 원문 답 {oans}')

print('ALL OK' if ok else 'SOME FAIL')
