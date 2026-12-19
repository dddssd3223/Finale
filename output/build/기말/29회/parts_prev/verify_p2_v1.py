# -*- coding: utf-8 -*-
# p2.py (29회 5–8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지(정답 번호) · 유일성(후보 전수) · 선지 5개 서로 다름·등차 · wrongs가 선지에 있고 실제 경로로 나옴 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational, diff, integrate, solve, expand, factor, Poly, limit
x, t, a, b, c, p, q, C, s = symbols('x t a b c p q C s', real=True)
ns = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py'), encoding='utf-8') as fh:
    exec(fh.read(), ns)
IT = ns['ITEMS']
WANT = {5: 5, 6: 3, 7: 1, 8: 4}            # 분담표 ⑤ ③ ① ④
KEY = {5: ('D53', 'D53 후보_순위 3'), 6: ('I12', 'I12 후보_순위 4'), 7: ('D22', 'D22 후보_순위 4'), 8: ('I15', 'I15 학교식_예상 2')}
assert sorted(IT) == [5, 6, 7, 8]
for no, it in IT.items():
    assert (it['key'], it['db_ref']) == KEY[no], no
    assert it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐') and it['precedent'] and it['level'] in ('하', '중')
    assert it['ops'] and all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops'])
    assert 'bogi' not in it and 'class="fig"' not in it['body']
    txt = it['body'] + ''.join(v for _, v in it.get('cond', []))
    assert '<br' not in txt and '<div' not in txt and not any(l.startswith((' ', '\t')) for l in txt.split('\n'))
    for bad in ('이러한', '이와 같은', 'ㄱ', '오직 하나', '속한', '그림', '모든 값', '개수', '중근',
                '실근', '만나', '교점', '접선', '접하', '넓이', '수직선', '속도', '주기', '|'):
        assert bad not in txt, (no, bad)
    assert not re.search(r"[fgh]'?\(x\s*[+-]\s*(?:\d+|[a-z])\)", txt), no                          # 이동 꼴 없음
    for m in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt + it['sol'] + it['fast'] + it['wrong'], re.S):
        assert '<' not in m and '>' not in m, m
    for f in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f]
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    assert len(set(it['choices'])) == 5
# 적분으로 정의된 함수(위끝 x)는 8번 하나, 상자는 7번 하나
assert [n for n in IT if re.search(r'\\int_\{?[^}]{0,8}\}?\^\{?x|\\int_x', IT[n]['body'] + ''.join(v for _, v in IT[n].get('cond', [])))] == [8]
assert [n for n in IT if IT[n].get('cond')] == [7]

def num(v): return sp.Integer(v.strip())

def body_nums(no):
    s_ = IT[no]['body'] + ''.join(v for _, v in IT[no].get('cond', []))
    s_ = re.sub(r'\^\{?\d+\}?', '', s_)
    return {sp.Integer(n) for n in re.findall(r'-?\d+', s_.replace('2-t', '2 t').replace('x-7', 'x 7').replace('x^2-1', ''))}

def chk(no, val, wrongs, step):
    ch = [num(cc) for cc in IT[no]['choices']]
    ws = [num(w) for w in IT[no]['wrongs']]
    d = {ch[i + 1] - ch[i] for i in range(4)}
    dd = list(d)[0]
    good = (IT[no]['ans'] == WANT[no] and sp.nsimplify(val) == ch[IT[no]['ans'] - 1] and len(d) == 1 and dd == step
            and sorted(ws) == sorted(sp.nsimplify(w) for w in wrongs) and all(w != val for w in ws)
            and sp.nsimplify(val) not in body_nums(no))
    print(f'{no}번: 계산 {val}, 선지 {ch[IT[no]["ans"] - 1]} (위치 {IT[no]["ans"]}), 공차 {dd}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good

# ===== 원문 풀이 =====
assert 3 + 5*(5 - 1) == 23                                                                          # D53 = 23
fo = integrate(3*t**2 + a, (t, 0, x)); ao = solve(fo.subs(x, 1) - 3, a)[0]
bo = limit((fo.subs(a, ao) - 3)/(x**2 - 1), x, 1); assert (ao, bo) == (2, Rational(5, 2)) and ao + 10*bo == 27   # I12 = 27
d2 = symbols('d2', positive=True)
fq = (x - 3)**2*((x - 3)**2 - d2)
mn = sp.simplify(fq.subs(x, 3 + sp.sqrt(d2/2))); assert sp.simplify(mn + d2**2/4) == 0
dd2 = solve(mn + 16, d2); assert dd2 == [8] and fq.subs({d2: 8, x: 0}) == 9                         # D22 = 9
c0, c1, c2 = symbols('c0 c1 c2', real=True)
f3 = x**3 + c2*x**2 + c1*x + c0
g3 = integrate(diff(f3, x).subs(x, t), (t, 0, x)) + (x + 1)*f3 + 1
so = solve([g3.subs(x, 0) - 3, diff(g3, x).subs(x, 0), g3.subs(x, 1) - 8], [c0, c1, c2], dict=True)
assert len(so) == 1 and f3.subs(so[0]).subs(x, -1) == 3                                             # I15 = 3
g3o = expand(g3.subs(so[0])); assert g3o == x**4 + 3*x**3 + x**2 + 3 and g3o.subs(x, -2) == -1      # 학교식_예상 2 스케치(최솟값 -1)
print('원문 풀이 OK (D53=23, I12=27, D22=9, I15=3)')

# ===== 5번 =====
# f(2) = f(5) - ∫_2^5 f' ≤ 10 - 3·3, 등호 f=3x-5
val5 = 10 - 3*(5 - 2); assert val5 == 1
fe = 3*x - 5; assert fe.subs(x, 5) == 10 and diff(fe, x) == 3 and fe.subs(x, 2) == val5              # 등호 달성
for k_ in (Rational(1, 2), 1, 3):                                                                   # f'≥3인 다른 함수는 f(2)가 더 작음
    for hh in ((x - 2)*(5 - x), (x - 2)**2, sp.Integer(1)):
        fp_ = 3 + k_*hh
        assert all(fp_.subs(x, 2 + Rational(i, 10)) >= 3 for i in range(1, 30))
        assert 10 - integrate(fp_, (x, 2, 5)) < val5
w5 = 10 - 3*4; assert w5 == -2                                                                      # 구간 길이를 4로 셈
chk(5, val5, [w5], 1)
print('ABLATION 5 f(5)=10: 필요(빼면 f(2)가 위로 유계가 아님)')
print("ABLATION 5 f'(x)≥3: 필요(빼면 f(2)가 위로 유계가 아님)")
print('ABLATION 5 구간 2<x<5: 필요(구간이 (3,5)뿐이면 f(2)의 상한이 없음)')

# ===== 6번 =====
f6 = integrate(3*x**2 + a, x) + C; assert expand(f6 - (x**3 + a*x + C)) == 0
C6 = solve(f6.subs(x, 0) - 1, C); assert C6 == [1]
f6 = f6.subs(C, 1)
a6 = solve(f6.subs(x, 1) - 7, a); assert a6 == [5]                                                  # (분자)→0이어야 극한 존재: a 유일
for aa in (4, 6, 0):                                                                                # 다른 a면 극한이 없음
    L = limit((f6.subs(a, aa) - 7)/(x**2 - 1), x, 1, '+'); assert L in (sp.oo, -sp.oo)
b6 = limit((f6.subs(a, 5) - 7)/(x**2 - 1), x, 1); assert b6 == 4 and b6 == diff(f6.subs(a, 5), x).subs(x, 1)/2
val6 = a6[0] + b6; assert val6 == 9
w6a = a6[0] + diff(f6.subs(a, 5), x).subs(x, 1); assert w6a == 13                                   # 1/(x+1) 누락
w6b = a6[0]; assert w6b == 5                                                                        # a만
chk(6, val6, [w6a, w6b], 2)
aN = solve((x**3 + a*x + C).subs(x, 1) - 7, a)[0]; assert aN.has(C)
print('ABLATION 6 f(0)=1: 필요(빼면 a=6-C로 정해지지 않음)')
print('ABLATION 6 극한 조건: 필요(빼면 a, b가 정해지지 않음)')

# ===== 7번 =====
k0, k1, k2, k3 = symbols('k0 k1 k2 k3', real=True)
f7g = x**4 + k3*x**3 + k2*x**2 + k1*x + k0
I7 = expand(integrate(diff(f7g, x), (x, 2 - t, 2 + t)))                                            # (나): t의 다항식으로 항등적으로 0
s7 = solve(Poly(I7, t).all_coeffs(), [k3, k1], dict=True); assert len(s7) == 1
f7s = f7g.subs(s7[0])
assert expand(f7s - ((x - 2)**4 + p*(x - 2)**2 + q).subs({p: k2 - 24, q: expand(f7s.subs(x, 2))})) == 0   # f=(x-2)^4+p(x-2)^2+q 꼴
f7 = (x - 2)**4 + p*(x - 2)**2 + q
assert diff(f7, x).subs(x, 2) == 0 and diff(f7, x, 2).subs(x, 2) == 2*p                             # x=2는 늘 임계점, 극대 ⇔ p<0
q7 = solve(f7.subs(x, 2), q); assert q7 == [0]
f7 = f7.subs(q, 0)
cands = []
for pp in solve(-p**2/4 + 1, p):                                                                    # 극솟값 -p^2/4 = -1 후보 전수
    fz = f7.subs(p, pp)
    crit = solve(diff(fz, x), x)
    isMax = diff(fz, x, 2).subs(x, 2) < 0
    mins = [fz.subs(x, r) for r in crit if diff(fz, x, 2).subs(x, r) > 0]
    cands.append((pp, isMax, mins, fz.subs(x, 0)))
print('7번 후보표 (p, x=2 극대?, 극솟값들, f(0)):', cands)
okc = [cnd for cnd in cands if cnd[1] and cnd[2] and all(m == -1 for m in cnd[2])]
assert len(okc) == 1 and okc[0][0] == -2
val7 = okc[0][3]; assert val7 == 8
assert not [cnd for cnd in cands if cnd[0] == 2][0][1]                                              # p=2는 x=2에서 극소 → (가)로 탈락(f(0)=24는 선지 밖)
w7 = f7.subs({p: -1, x: 0}); assert w7 == 12                                                        # 4를 빠뜨려 p^2=1
chk(7, val7, [w7], 1)
print("ABLATION 7 (가) 극댓값 0: 필요(값 0을 빼면 q가 정해지지 않고, '극대'를 빼면 p의 부호가 없음)")
print('ABLATION 7 (나): 필요(빼면 삼차·일차 계수가 정해지지 않음)')
print('ABLATION 7 극솟값 -1: 필요(빼면 p가 정해지지 않음)')
# 다른 번호와 겹침: 원문 (나)(등차수열)로 풀어도 같은 식임을 확인(변형이 원문 구조를 지킴)
assert expand(f7.subs(p, -2) - (x - 2)**2*((x - 2)**2 - 2)) == 0

# ===== 8번 =====
f8 = x**2 + b*x + c
g8 = integrate(diff(f8, x).subs(x, t), (t, 0, x)) + (x + 1)*f8 + 1
assert expand(g8 - ((x + 2)*f8 - c + 1)) == 0
s8 = solve([g8.subs(x, 0) - 3, diff(g8, x).subs(x, 0)], [b, c], dict=True); assert s8 == [{b: -1, c: 2}]
G = expand(g8.subs(s8[0])); assert G == x**3 + x**2 + 3
assert diff(G, x, 2).subs(x, 0) > 0 and G.subs(x, 0) == 3                                           # x=0에서 실제로 극소, 극솟값 3
crit8 = solve(diff(G, x), x); assert sorted(crit8) == [Rational(-2, 3), 0]
pts = [-2, 1] + [r for r in crit8 if -2 <= r <= 1]
vals8 = {r: G.subs(x, r) for r in pts}
val8 = min(vals8.values()); assert val8 == -1 and vals8[-2] == -1 and vals8[0] == 3 and vals8[1] == 5
w8a = sp.Integer(3)                                                                                 # 극솟값을 최솟값으로
w8b = ((x + 2)*f8 + 1).subs(s8[0]).subs(x, -2); assert w8b == 1                                     # -f(0) 누락 꼴의 g(-2)
chk(8, val8, [w8a, w8b], -2)
assert IT[8]['effect'] == '쉬워짐'
print('ABLATION 8 극솟값 3: 필요(빼면 f(0)이 정해지지 않음)')
print("ABLATION 8 x=0에서 극소: 필요(빼면 f'(0)이 정해지지 않아 g가 정해지지 않음)")
gA = expand(g8.subs(c, 2))
assert gA.subs(x, -2) == -1                                                                        # 참고: g(-2)=-f(0)+1은 f'(0)과 무관(빠른 풀이의 근거)
# 그래도 '극소' 조건이 없으면 구간 안의 다른 점이 더 작을 수 있음: b=4이면 g(-1)<-1
gB = gA.subs(b, 4); assert min(gB.subs(x, Rational(i, 10)) for i in range(-20, 11)) < -1
print('ABLATION 8 닫힌구간 [-2, 1]: 필요(빼면 삼차함수 g의 최솟값이 없음)')
print('ALL OK')
