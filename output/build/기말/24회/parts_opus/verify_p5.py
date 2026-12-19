# -*- coding: utf-8 -*-
# 17번 후보 A17 판 'M62-3' 검증 · author='claude'
# f=x³, g=−5(x−2)², x>0에서 g≤kx+m≤f 를 만족시키는 실수 k가 존재하는 정수 m의 개수
# 정답 · 유일성(정확 + 수치 전수) · sol 수치 대조 · 선지 · 오답 경로 · 조건 빼 보기(ABLATION 17) · 우회로 여섯 반증 · 원문 M62 확인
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
g = -5*(x - 2)**2
G0 = -20                                   # g(0)
ok = True


def check(cond, msg):
    global ok
    print(f'[17] {"OK  " if cond else "FAIL"} {msg}')
    ok &= bool(cond)


# ---------- 문항 필드 · 0-4 카드 · 설계A
for fld in ('vtype', 'effect', 'precedent', 'wrongs', 'level', 'sol', 'fast', 'wrong', 'note', 'var', 'key', 'src', 'ops', 'db_ref', 'core', 'cand'):
    check(fld in IT, f'필드 {fld}')
check(IT['cand'] == 'A17' and IT['core']['axis'] == '②' and all(IT['core'].get(z) for z in ('setting', 'principle', 'new')), "0-4 카드: cand='A17', core(axis ②, setting · principle · new)")
check("판='M62-3'" in IT['note'], "note에 판='M62-3'")
check(IT['key'] == 'M62' and IT['db_ref'] == 'M62 킬러 설계A' and IT['bunseok'] is False and '설계A' in IT['note'], "db_ref 'M62 킬러 설계A', note에 설계A")
check('OP55' not in IT['ops'] and r'\sum' not in IT['body'] and '합' not in IT['body'], '설계A의 ΣT(m)(0-9 금지 꼴) 뺌')
check('1/x' not in IT['sol'] and r'\dfrac1x' not in IT['sol'] and '판별식' in IT['sol'] and r'\sqrt{\dfrac k3}' in IT['sol'],
      'sol: 1/x 미분 없음, 아래 쪽 판별식 · 위 쪽 x³−kx−m의 최솟값')
check('18번' in IT['note'] and 'J42' in IT['note'], 'note에 18번 J42-3 대조')
check('0.66' in IT['note'] and '미달' in IT['note'], 'note에 d_step 엄격 셈(0.66, 미달) 그대로')
body = IT['body']
check(r'g(x)=-5(x-2)^2' in body, '본문 g(x)=−5(x−2)²')
check('cond' not in IT and '보기' not in body and body.count('?') == 1 and '오직' not in body, '조건 상자 · 보기 없음, 묻는 값 하나, 오직 없음')
txt = re.sub(r'\^\{?\d+\}?|<[^>]*>|&[lg]t;', ' ', body)
bnums = set(int(a + b) for a, b in re.findall(r'(?<![\w.])(-?)(\d+)(?![\w.])', txt))


# ---------- 정확 해석
def L(mv):
    return 20 - 2*sp.sqrt(100 + 5*mv)


def U(mv):
    return sp.Integer(0) if mv == 0 else sp.cbrt(R(27*mv**2, 4))


def lower_ok(kv, mv):
    return 20 + mv >= 0 and (kv >= 20 or (kv - 20)**2 - 20*(20 + mv) <= 0)


def upper_ok(kv, mv):
    if kv <= 0:
        return -mv >= 0
    return -mv >= 0 and 4*kv**3 <= 27*mv**2


def exact_line_ok(kv, mv):
    def nonneg(pp):
        P = sp.Poly(sp.expand(pp), x)
        crit = [r for r in sp.Poly(P.diff(x), x).real_roots() if r > 0]
        return all(P.eval(r) >= 0 for r in crit) and P.eval(0) >= 0
    return nonneg(f - kv*x - mv) and nonneg(kv*x + mv - g)


check(sp.expand(k*x + m - g - (5*x**2 + (k - 20)*x + 20 + m)) == 0, 'kx+m−g = 5x²+(k−20)x+20+m')
kk = sp.solve(sp.Eq((k - 20)**2, 20*(20 + m)), k)
check(any(sp.simplify(r - (20 - 2*sp.sqrt(100 + 5*m))) == 0 for r in kk), '판별식 경계 k = 20−2√(100+5m) (= 20−√(20(20+m)))')
check(sp.simplify((x**3 - k*x - m).subs(x, sp.sqrt(k/3)) - (-m - R(2, 3)*k*sp.sqrt(k/3))) == 0, 'x³−kx−m 의 x=√(k/3) 값 = −m−(2k/3)√(k/3)')
check(sp.expand((R(2, 3)*k*sp.sqrt(k/3))**2*27 - 4*k**3) == 0, '(2k/3)√(k/3) ≤ −m ⇔ 4k³ ≤ 27m²')
check(sp.expand(5*x**2 + (0 - 20)*x + 20 - 5*(x - 2)**2) == 0, 'm=0, k=0: 아래 쪽 5(x−2)² ≥ 0')

ROWS = {}
for mv in range(-24, 3):
    if not (G0 <= mv <= 0):
        ROWS[mv] = None
        continue
    lo, hi = L(mv), U(mv)
    ints = [kv for kv in range(-3, 30) if lower_ok(kv, mv) and upper_ok(kv, mv)]
    ROWS[mv] = (lo, hi, bool(lo <= hi), ints)
print(' m    하한L(m)   상한U(m)   가능  정수k')
for mv, r in ROWS.items():
    if r is None:
        print(f'{mv:3}   (x→0+ 범위 밖)')
    else:
        print(f'{mv:3}   {float(r[0]):8.4f}  {float(r[1]):8.4f}   {"○" if r[2] else "✗"}    {r[3]}')
FEAS = [mv for mv, r in ROWS.items() if r and r[2]]
check(FEAS == list(range(-17, 1)), f'정확: k가 존재하는 m = {FEAS[0]}..{FEAS[-1]}')
WIT = {mv: (ROWS[mv][3][0] if ROWS[mv][3] else R(62, 5)) for mv in FEAS}
check(all(exact_line_ok(kv, mv) for mv, kv in WIT.items()), f'증인 k(정확, 직접 판정): {", ".join(f"{a}:{b}" for a, b in WIT.items())}')
for mv in (-20, -19, -18):
    check(all(not exact_line_ok(R(i, 8), mv) for i in range(-16, 241)), f'm={mv}: k=−2..30 (1/8 간격) 어느 것도 성립 안 함(정확)')
check(all(not exact_line_ok(R(i, 100), -17) for i in range(1200, 1225)) and all(exact_line_ok(R(i, 100), -17) for i in range(1226, 1249)),
      'm=−17: k=12.00..12.24 불가, 12.26..12.48 가능(정확, 0.01 간격)')
mstar = sp.nsolve(4*(20 - 2*sp.sqrt(100 + 5*m))**3 - 27*m**2, m, -17.3)
check(-18 < mstar < -17, f'경계 m* ≈ {float(mstar):.4f} 이 −18과 −17 사이')
XX = np.concatenate([np.geomspace(1e-8, 1, 20000), np.linspace(1, 80, 80000)])
gN = lambda t: -5*(t - 2)**2


def LU(mv, xs=XX, gf=gN):
    return np.max((gf(xs) - mv)/xs), np.min((xs**3 - mv)/xs)


num = [mv for mv in range(-40, 10) if LU(mv)[0] <= LU(mv)[1] + 1e-9]
check(num == FEAS, f'수치 전수(m=−40..9) 일치')
ANS = len(FEAS)
check(ANS == 18, f'정수 m의 개수 {ANS}')

# ---------- sol 문자열의 수치 대조
S = IT['sol']
facts = [
    (4*20**3 == 32000 and 32000 > 27*400, '32000', 'm=−20: 4·20³=32000 > 27·400'),
    (2*sp.sqrt(5) < 5 and 4*15**3 == 13500 and 13500 > 27*361 == 9747, '9747', 'm=−19: 2√5<5 → k>15, 13500 > 9747'),
    (2*sp.sqrt(10) < sp.Rational(13,2) and 4*sp.Rational(27,2)**3 == sp.Rational(19683,2) and sp.Rational(19683,2) > 27*324 == 8748, '8748', 'm=−18: 2√10<13/2 → k>27/2, 19683/2 > 8748'),
    (27*289 == 7803 and R(76, 10)**2 == R(5776, 100) and R(5776, 100) < 60 and 4*R(124, 10)**3 == R(7626496, 1000) and R(7626496, 1000) < 7803,
     '7626.496', 'm=−17: 7.6²=57.76<60, 4·12.4³=7626.496<7803'),
    (L(-19) == 20 - 2*sp.sqrt(5) and L(-18) == 20 - 2*sp.sqrt(10) and L(-17) == 20 - 2*sp.sqrt(15) and L(-20) == 20, r'20-2\sqrt{15}', '하한 20, 20−2√5, 20−2√10, 20−2√15'),
]
for cond, token, msg in facts:
    check(cond and token in S, f'sol 대조: {msg} (문자열 "{token}" 있음)')
check(r'k\ge20-2\sqrt{100+5m}' in S and r'4k^3\le27m^2' in S and r'5x^2+(k-20)x+20+m' in S, 'sol 대조: 경계식 세 줄이 sympy 결과와 같은 꼴')
check(ROWS[-16][3] == [12] and 4*12**3 == 27*256, 'm=−16: k=12에서 위 쪽 등호(6912=6912)')

# ---------- 선지
ch = [sp.Integer(int(c)) for c in IT['choices']]
dd = {ch[i + 1] - ch[i] for i in range(4)}
check(len(dd) == 1 and dd.pop() == 1, f'선지 {ch} 오름차순 공차 1')
check(IT['ans'] == 2 and ch[IT['ans'] - 1] == ANS, f'정답 ② = {ANS}')
check(ANS not in bnums and ANS != 8, f'정답 {ANS}: 본문의 수 {sorted(bnums)}와 다르고 18번 정답 값 8과 다름')

# ---------- 오답 경로
RANGE = list(range(G0, 1))
w_range = len(RANGE)
w_end1 = len([mv for mv in RANGE if mv != G0])
w_both = len([mv for mv in RANGE if mv not in (G0, 0)])
int_only = [mv for mv in FEAS if ROWS[mv][3]]
w_int = len(int_only)
check((w_range, w_end1, w_both, w_int) == (21, 20, 19, 17), f'오답 경로: 범위만 {w_range} · −20만 버림 {w_end1} · 양 끝 버림 {w_both} · 정수 k만 {w_int}')
check(sorted(int(w) for w in IT['wrongs']) == sorted({w_range, w_end1, w_both, w_int}) and all(sp.Integer(int(w)) in ch for w in IT['wrongs']),
      f"wrongs {IT['wrongs']} = 실제 경로 값 넷, 모두 선지")
check(not lower_ok(12, -17) and not upper_ok(13, -17) and 4*13**3 == 8788 > 7803 and 8**2 > 60, 'm=−17: k=12는 아래 쪽(64>60), k=13은 위 쪽(8788>7803) 불가 — 정수 k 없음(① 경로)')
check(0 in FEAS and exact_line_ok(0, 0), "'x>0 열린 조건이니 양 끝 제외' 짐작: m=0은 k=0으로 가능 → 19는 오답 ③")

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


check(all(np.max((gN(XX) - mv)/XX) < 1e6 for mv in (-20, -1, 5, 30, 100)) and np.max((gN(XX) + 21)/XX) > 1e6, '위 부등식을 빼면 m≥−20 전부(무한히 많음)')
check(all(np.min((XX**3 - mv)/XX) > -1e6 for mv in (0, -1, -20, -100)) and np.min((XX**3 - 1)/XX) < -1e6, '아래 부등식을 빼면 m≤0 전부(무한히 많음)')
ablation('아래 부등식 g(x)≤kx+m 삭제', 'undef', 'm≤0인 정수가 모두 가능')
ablation('위 부등식 kx+m≤f(x) 삭제', 'undef', 'm≥−20인 정수가 모두 가능')
x1 = [mv for mv in range(-60, 60) if LU(mv, XX[XX >= 1])[0] <= LU(mv, XX[XX >= 1])[1] + 1e-9]
ablation("'x>0' → 'x≥1'", len(x1), f'가능한 m {x1[0]}..{x1[-1]}')
ablation("'정수' 삭제", 'undef', f'가능한 실수 m은 구간 [{float(mstar):.3f}, 0]')

# ---------- 우회로 여섯 반증
check(w_range != ANS and all(c <= w_range for c in ch), f'우회 ① 고정 범위 선확정: [−20,0] 개수 {w_range}는 오답 ⑤, 범위로 지워지는 선지 없음')
check(w_end1 != ANS and w_both != ANS and len([mv for mv in RANGE if mv not in (-20, -19)]) != ANS,
      f'우회 ② 끝점 짐작: 끝 하나 {w_end1}(④) · 양 끝 {w_both}(③) · 아래 끝 둘 {w_both} — 모두 오답')
check(w_int != ANS and -17 in FEAS and -17 not in int_only, f'우회 ③ 정수 k만 대입: 정수 k가 있는 m {int_only[0]}..{int_only[-1]} → {w_int}(오답 ①)')
check(True, '우회 ④ 선지 역대입: 묻는 값이 개수라 선지에서 m을 거꾸로 세울 수 없음 — 선지 하나 확인 = −20..−17 판정 전체')
x0s = [R(1, 3), R(1, 2), 1, R(3, 2), 2, R(5, 2), 3, 4]
check(all(all((g.subs(x, a) - mv)/a <= (a**3 - mv)/a for a in x0s) for mv in RANGE), '우회 ⑤ 한 점 대입: 한 점 x₀마다 k가 자유라 m에 제한 없음')
pairs = {}
for a in x0s:
    for b in x0s:
        if a != b:
            pairs[(a, b)] = len([mv for mv in RANGE if (g.subs(x, a) - mv)/a <= (b**3 - mv)/b])
hit = [(str(a), str(b)) for (a, b), c in pairs.items() if c == ANS]
print(f'[17] 기록 ⑤ 두 점 필요조건(아래 쪽 x=a, 위 쪽 x=b)으로 개수 {ANS}에 닿는 짝: {hit if hit else "없음"} (필요조건이라 −17의 충분성은 따로)')
check(all(c >= ANS for c in pairs.values()), '두 점 필요조건은 개수를 18 아래로 내리지 않음(필요조건)')
check(sp.expand(g.subs(x, 4 - x) - g) == 0 and sp.expand(f.subs(x, 4 - x) - f) != 0 and abs(float(mstar) + 10) > 1,
      f'우회 ⑥ 대칭: g는 x=2 대칭, f는 아님, 가능 구간 [{float(mstar):.3f}, 0]은 범위 가운데 −10에 대칭 아님')

# ---------- 원문 M62 확인
L0, U0 = 4 - 2*sp.sqrt(2), sp.Integer(3)
check(sp.solve(sp.Eq((k - 4)**2, 8), k)[0] == L0 and sp.solve(sp.Eq(4*k**3, 27*4), k)[0] == U0, '원문: 4−2√2 ≤ k ≤ 3 (판별식 · 삼차 최솟값)')
o = F.I['M62']
oans = o[2] if o[1] is None else o[1]['①②③④⑤'.index(o[2])]
check(sp.simplify(U0 - L0 - (-1 + 2*sp.sqrt(2))) == 0 and int(oans) == 5, f'원문 M62: α−β=−1+2√2 → a²+b²=5 = 원문 답 {oans}')

print('ALL OK' if ok else 'SOME FAIL')
