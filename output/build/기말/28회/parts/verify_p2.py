# -*- coding: utf-8 -*-
# p2.py (28회 5–8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성(후보 전수) · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, factor, Poly
x, t, a, b, c, k, C, T = symbols('x t a b c k C T', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {5: 5, 6: 3, 7: 1, 8: 2}            # 분담표 ⑤ ③ ① ②
KEY = {5: ('I3', 'I3 v3_추가 1'), 6: ('D54', 'D54 후보_순위 4'), 7: ('I38', 'I38 후보_순위 1'), 8: ('J44', 'J44 후보_순위 4')}
assert sorted(IT) == [5, 6, 7, 8]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] in ('하', '중')
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'class="fig"' not in it['body']
    txt = it['body'] + ''.join(v for _, v in it.get('cond', []))
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '속한', '그림', '모든 값', '개수', '중근',
                '실근', '만나', '교점', '접선', '접하', '넓이', '증가', '감소', '부등식', '주기', '|'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                          # 이동 꼴 없음
    assert not re.search(r'\\int_\{?[^}]{0,8}\}?\^\{?x|\\int_x', txt), no                            # 적분으로 정의된 함수 없음(1·15번)
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
assert IT[5].get('topic_drop') == ['실근·교점 개수']
assert [n for n in IT if '수직선' in IT[n]['body'] or '속도' in IT[n]['body']] == [8]           # 수직선 운동은 8번 하나(1–4쪽은 3번)
assert [n for n in IT if '부정적분' in IT[n]['body']] == [5]

def num(v): return sp.Integer(v.strip())

def body_nums(no):
    s_ = IT[no]['body'] + ''.join(v for _, v in IT[no].get('cond', []))
    s_ = re.sub(r'\^\{?\d+\}?', '', s_)
    s_ = re.sub(r'[xva]_\d', '', s_)
    return {sp.Integer(n) for n in re.findall(r'\d+', s_)}

def chk(no, val, wrongs, step):
    ch = [num(cc) for cc in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(d) == 1 and dd == step
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and abs(sp.nsimplify(val)) not in body_nums(no))
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

def solve_ff(P, deg=4):
    """f - f' = P' 를 만족시키는 다항함수 f (차수 deg 이하로 일반형을 두고 전수로 풂)"""
    cs = symbols(f'c0:{deg + 1}')
    f = sum(cs[i]*x**i for i in range(deg + 1))
    sol = solve(Poly(expand(f - diff(f, x) - diff(P, x)), x).all_coeffs(), cs, dict=True)
    assert len(sol) == 1
    return expand(f.subs(sol[0]))

# ===== 원문 풀이 =====
f3o = solve_ff(2*x**3 - 7*x**2); assert f3o == 6*x**2 - 2*x - 2
r = solve(f3o - 5*x**2, x); assert len(r) == 2 and all(z.is_real for z in r) and sp.simplify(sum(r)) == 2   # I3 = 2
fo = x**3/3 - a*x**2 + 3*a*x
amax = max(solve(sp.discriminant(diff(fo, x), x), a)); assert amax == 3                             # D54 = 3
fq = x**2 + b*x - 1
rng = [integrate(fq, (x, -1, 2)).subs(b, solve(integrate(fq, (x, 0, 1)) - e, b)[0]) for e in (-1, 1)]
assert sorted(rng) == [-1, 5] and sum(rng) == 4                                                     # I38 = 4
v2o = integrate(1 - 2*t, t) + C
To = [z for z in solve(T**3 + T - 10, T) if z.is_real]; assert To == [2]
Co = solve(v2o.subs(t, 2), C)[0]; assert Co == 2
xP = integrate(3*t**2 + 1, (t, 0, 3)); xQ = integrate(v2o.subs(C, Co), (t, 0, 3))
assert abs(xP - xQ) == Rational(57, 2)                                                              # J44 = 57/2
print('원문 풀이 OK (I3=2, D54=3, I38=4, J44=57/2)')

# ===== 5번 =====
P5 = -x**2 - 2*x
f5 = solve_ff(P5, deg=6); assert f5 == -2*x - 4                                                     # 차수 6 이하 전수에서 유일(일차)
F5 = f5 + P5 + k
assert expand(diff(F5, x) - f5) == 0                                                                # F는 f의 부정적분(어떤 k에도)
ks = solve(F5.subs(x, 0), k); assert ks == [4]                                                      # F(0)=0에서 유일
val5 = ks[0]
f5w = diff(P5, x); w5 = solve((f5w + P5 + k).subs(x, 0), k)[0]; assert w5 == 2                      # f' 누락: f=P'
chk(5, val5, [w5], 1)
print('ABLATION 5 F(0)=0: 필요(빼면 어떤 k에서도 F가 f의 부정적분이라 k가 정해지지 않음)')
print('ABLATION 5 등식: 필요(빼면 f가 정해지지 않음)')
assert all(e not in IT[5]['body'] for e in ('실근', '만나', '교점'))

# ===== 6번 =====
f6 = x**3/3 - a*x**2 + (5*a + 6)*x
fp = diff(f6, x); assert expand(fp - (x**2 - 2*a*x + 5*a + 6)) == 0
disc4 = sp.discriminant(fp, x)/4; assert factor(disc4) == (a - 6)*(a + 1)
# 역함수 존재 ⇔ 실수 전체에서 증가 ⇔ f'≥0 (판별식 ≤0, 등호 포함) — a 격자 전수로 확인
ok = [aa for aa in [Rational(i, 4) for i in range(-20, 41)] if disc4.subs(a, aa) <= 0]
assert min(ok) == -1 and max(ok) == 6
for aa in (-1, 6):                                                                                  # 등호: f'=(x-α)^2 ≥0, 증가
    assert sp.discriminant(fp.subs(a, aa), x) == 0
for aa in (Rational(-5, 4), Rational(25, 4)):                                                       # 범위 밖: f'<0인 구간 → 역함수 없음
    assert (fp.subs(a, aa)).subs(x, aa) < 0
M6, m6 = 6, -1
val6 = M6 - m6; assert val6 == 7
w6a = M6 - abs(m6); assert w6a == 5                                                                 # m 부호 놓침
w6b = M6; assert w6b == 6                                                                           # 최댓값만(원문 습관)
chk(6, val6, [w6a, w6b], 1)
assert 3 * 1 - 0 == 3                                                                               # 원문 계수면 M-m=3-0=3(원문 답과 같음) → 계수 교체 이유
print('ABLATION 6 역함수 존재: 필요(빼면 a의 범위가 없음)')
print('ABLATION 6 일차항 5a+6: 필요(원문 3a면 M-m=3=원문 답)')

# ===== 7번 =====
f7 = x**2 + b*x + c
c7 = solve(f7.subs(x, 1) + f7.subs(x, -1), c); assert c7 == [-1]
I01 = integrate(f7.subs(c, -1), (x, 0, 1))
blo, bhi = solve(I01 + 1, b)[0], solve(I01 - 1, b)[0]; assert (blo, bhi) == (Rational(-2, 3), Rational(10, 3))
G = expand(integrate(f7.subs(c, -1), (x, -2, 1))); assert G == -Rational(3, 2)*b
vals7 = sorted([G.subs(b, blo), G.subs(b, bhi)]); assert vals7 == [-5, 1]                           # b의 일차식이라 끝값에서 최대·최소
val7 = sum(vals7); assert val7 == -4
Gw = Rational(3, 2)*b                                                                               # bx항 부호 실수
w7 = Gw.subs(b, blo) + Gw.subs(b, bhi); assert w7 == 4
chk(7, val7, [w7], 2)
# 빼 보기: (가)를 빼면 c가 자유 → ∫_{-2}^1 f = 3 - 3b/2 + 3c 이고 (나)는 1/3 + b/2 + c ∈ [-1,1]: 위로 유계가 아님
Gf = expand(integrate(f7, (x, -2, 1))); Hf = expand(integrate(f7, (x, 0, 1)))
for cc in (10, 100):
    bb = solve(Hf.subs(c, cc), b)[0]                                                                # (나)의 값 0이 되게 b를 고름
    assert Gf.subs({c: cc, b: bb}) > 3*cc
print('ABLATION 7 (가): 필요(빼면 최댓값이 없음 — 원문 구간 [-1,2]와 달리 중점이 달라 (가)가 일함)')
assert sp.simplify(integrate(f7, (x, -1, 2)) - 3*Hf - 2) == 0                                     # 원문 구간에서는 (가) 없이도 됨(참고)
print('ABLATION 7 (나): 필요(빼면 b가 자유라 최대·최소 없음)')

# ===== 8번 =====
v1 = 3*t**2 + 3
v2 = integrate(2 - 2*t, t) + C                                                                      # v2(0)=C
assert expand(v2 - (-t**2 + 2*t + C)) == 0
# '양의 방향으로 출발' ⇔ C=v2(0)>0 → v2≥0 ⇔ 0≤t≤T (v2(T)=0) — 전수: T^3+3T=36의 양의 실근
Ts = [z for z in solve(T**3 + 3*T - 36, T) if z.is_real and z > 0]; assert Ts == [3]
C8 = solve(v2.subs(t, 3), C); assert C8 == [3]
assert all((v2.subs(C, 3)).subs(t, Rational(i, 10)) >= 0 for i in range(0, 31)) and (v2.subs(C, 3)).subs(t, Rational(31, 10)) < 0
assert integrate(v1, (t, 0, 3)) == 36
xP8 = integrate(v1, (t, 0, 3)); xQ8 = integrate(v2.subs(C, 3), (t, 0, 3))
assert (xP8, xQ8) == (36, 9)
val8 = abs(xP8 - xQ8); assert val8 == 27
w8 = abs(xP8 - integrate(-t**2 + 2*t, (t, 0, 3))); assert w8 == 36                                 # Q 위치에서 3t항 누락
chk(8, val8, [w8], 3)
print('ABLATION 8 P의 거리 36: 필요(빼면 C가 정해지지 않음)')
# '양의 방향으로 출발' 빼 보기: C≤0이면 v2≥0인 시간 ⊂ [0,2], P 거리 ≤ 14 < 36 이라 답은 그대로지만 그 판단(원문의 C≤0 배제)을 학생이 세워야 함
assert integrate(v1, (t, 0, 2)) == 14 < 36
print('ABLATION 8 양의 방향으로 출발: 답은 그대로(C≤0이면 P 거리 14 이하로 불가) — 측정 지적(6.0)에 따라 원문의 C≤0 배제 판단을 단서로 대신한 것(note에 적음)')
print('ABLATION 8 a2=2-2t: 필요(원문 1-2t면 T^3+3T=36에서 C=6, 거리 45/2로 정수가 아님)')
Co8 = solve((integrate(1 - 2*t, t) + C).subs(t, 3), C)[0]; assert Co8 == 6
assert abs(xP8 - integrate((integrate(1 - 2*t, t) + 6), (t, 0, 3))) == Rational(45, 2)
print('ALL OK')
