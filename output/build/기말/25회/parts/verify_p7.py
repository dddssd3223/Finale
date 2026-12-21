# -*- coding: utf-8 -*-
# 서답형1 (자체, 가장 가까운 원문 J6) 검증 · author='claude'
import sympy as sp, os, sys, re
x, k, c, a, b = sp.symbols('x k c a b', real=True)
A, B, C = sp.symbols('A B C', positive=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---------- 원문 J6 직접 풀이: 답 6
body_o, ch_o, ans_o, _ = F.I['J6']
assert ans_o == '6' and r'3\int_a^c|f(x)|\,dx-4\int_a^c f(x)\,dx=10' in body_o
so = sp.solve([sp.Eq(A + C, 2 * B), sp.Eq(3 * (A + B + C) - 4 * (A - B + C), 10)], [B, C], dict=True)
assert len(so) == 1 and so[0][B] == 2 and sp.simplify((A + B + C).subs(so[0])) == 6
print('J6 원문 직접 풀이: B=2, 답 6 확인')

# ---------- 부호 배열: 최고차 양수, 근 a<0<b → (a,0)+, (0,b)-, (b,∞)+
for av, bv, kv in [(-2, 1, 1), (R(-1, 3), 5, R(7, 2)), (-7, R(1, 2), R(1, 9))]:
    g = kv * x * (x - av) * (x - bv)
    assert g.subs(x, R(av, 2)) > 0 and g.subs(x, R(bv, 2)) < 0 and g.subs(x, bv + 1) > 0 and g.subs(x, av - 1) < 0

# ---------- 본문
bd = S1['body']
assert r'최고차항의 계수가 양수인 삼차함수' in bd and r'\((a,\,0)\), \((0,\,0)\), \((b,\,0)\)' in bd
assert r'이 순서대로 등차수열' in bd and r'\int_a^c f(x)\,dx=3' in bd and r'a&lt;0&lt;b&lt;c' in bd
assert r'\int_a^0|f(x)|\,dx' in bd and r'\int_0^b|f(x)|\,dx' in bd and r'\int_b^c|f(x)|\,dx' in bd


# 일반 모델: f=k x(x-a)(x-b)에서 A, B, C를 직접 적분 (부호 판단 확인)
def ABC(av, bv, kv, cv):
    g = kv * x * (x - av) * (x - bv)
    return (sp.integrate(sp.Abs(g), (x, av, 0)), sp.integrate(sp.Abs(g), (x, 0, bv)), sp.integrate(sp.Abs(g), (x, bv, cv)),
            sp.integrate(g, (x, av, cv)), sp.integrate(sp.Abs(g), (x, av, cv)), g)


Ab, Bb, Cb, If, Iabs, _ = ABC(-2, 1, 1, 2)
assert sp.simplify(If - (Ab - Bb + Cb)) == 0 and sp.simplify(Iabs - (Ab + Bb + Cb)) == 0

# (1) 기호 풀이: A+C=2B, A-B+C=3 → B=3, A+B+C=9
s1 = sp.solve([sp.Eq(A + C, 2 * B), sp.Eq(A - B + C, 3)], [B, C], dict=True)
assert len(s1) == 1 and s1[0][B] == 3
ans1 = sp.simplify((A + B + C).subs(s1[0])); assert ans1 == 9
# (1) 실제 함수로 확인(여러 모양): f=k x(x-a)(x-1), B=3으로 k 맞추고 C=6-A인 c를 잡아 ∫f=3, ∫|f|=9
for av in [-2, R(-1, 2), -1]:
    g0 = x * (x - av) * (x - 1)
    A0 = sp.integrate(g0, (x, av, 0)); B0 = -sp.integrate(g0, (x, 0, 1))
    kv = 3 / B0; Av = kv * A0
    if not (0 < Av < 6): continue
    Cv = 6 - Av
    cv = sp.nsolve(sp.integrate(kv * g0, (x, 1, c)) - Cv, c, 3)
    assert cv > 1
    fI = sp.integrate(kv * g0, (x, av, cv)); assert abs(fI - 3) < 1e-9
    pieces = [sp.integrate(kv * g0, (x, av, 0)), -sp.integrate(kv * g0, (x, 0, 1)), sp.integrate(kv * g0, (x, 1, cv))]
    assert abs(pieces[0] + pieces[2] - 2 * pieces[1]) < 1e-9 and abs(sum(pieces) - 9) < 1e-9
print('S1 (1) OK: ∫f=B=3, ∫|f|=3B=9 (실제 삼차함수로도 확인)')

# (2) A=2C, A+C=6 → A=4, C=2, ∫_a^b f = A-B = 1
s2 = sp.solve([sp.Eq(A, 2 * C), sp.Eq(A + C, 6)], [A, C], dict=True)
assert s2 == [{A: 4, C: 2}]
ans2 = 4 - 3; assert ans2 == 1
# 존재: f=k x(x-a)(x-1), A:B=4:3 인 a<0
g0 = x * (x - a) * (x - 1)
A0 = sp.factor(sp.integrate(g0, (x, a, 0))); B0 = sp.factor(-sp.integrate(g0, (x, 0, 1)))
assert sp.expand(A0 - a**3 * (a - 2) / 12) == 0 and sp.expand(B0 + (2 * a - 1) / 12) == 0
roots = [r for r in sp.Poly(sp.expand(3 * a**3 * (a - 2) + 4 * (2 * a - 1)), a).nroots() if abs(sp.im(r)) < 1e-12 and sp.re(r) < 0]
assert len(roots) == 1; av = sp.re(roots[0]); assert abs(av + 1.1139) < 1e-3
kv = 3 / B0.subs(a, av); gg = kv * g0.subs(a, av)
cv = sp.nsolve(sp.integrate(gg, (x, 1, c)) - 2, c, 2)
Aval = sp.integrate(gg, (x, av, 0)); Bval = -sp.integrate(gg, (x, 0, 1)); Cval = sp.integrate(gg, (x, 1, cv))
assert abs(Aval - 4) < 1e-9 and abs(Bval - 3) < 1e-9 and abs(Cval - 2) < 1e-9
assert abs(sp.integrate(gg, (x, av, cv)) - 3) < 1e-9 and abs(sp.integrate(gg, (x, av, 1)) - 1) < 1e-9
assert abs(sp.integrate(gg, (x, av, 0)) - 2 * sp.integrate(gg, (x, 1, cv))) < 1e-9
print('S1 (2) OK: A=4, C=2, ∫_a^b f = 1 (존재: a≈%.4f, c≈%.4f)' % (av, cv))


def nums_of(s_): return [sp.Rational(v) for v in re.findall(r'-?\d+', ''.join(re.findall(r'\\\((.*?)\\\)', s_)))]
assert nums_of(S1['ans'][0]) == [ans1] and nums_of(S1['ans'][1]) == [ans2]

# 정답이 본문 수와 겹치지 않음, (2) != (1)
txt = bd + ''.join(q_[0] for q_ in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>', '', txt)))
assert nums == {'0', '2', '3'}, nums
assert str(ans1) not in nums and str(ans2) not in nums and ans1 != ans2

# 오답 값
assert (A + B + C).subs({A: 4, B: 3, C: 2}) - 6 == 3           # 부호 놓침: ∫f=∫|f|=3
assert 4 + 3 == 7                                              # (2) ∫_0^b f를 +B로
s2w = sp.solve([sp.Eq(C, 2 * A), sp.Eq(A + C, 6)], [A, C], dict=True); assert s2w[0][A] - 3 == -1   # C=2A로 거꾸로
for w in ['3', '7', '-1']: assert w in S1['wrong'], w
print('오답 OK: 3, 7, -1')


def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
# 등차를 빼면 ∫|f| = 3 + 2B 로 B에 따라 달라짐
assert {sp.simplify((A + B + C).subs(C, 3 + B - A)).subs(B, bv) for bv in [1, 2, 4]} == {5, 7, 11}
abl('등차수열', '필요(없으면 ∫|f|=3+2B, 값이 정해지지 않음)')
# ∫_a^c f=3을 빼면 B가 정해지지 않음
assert len({(3 * bv) for bv in [1, 2, 3]}) == 3
abl('∫_a^c f=3', '필요(없으면 ∫|f|=3B, B 미정)')
# (2) 비율 조건을 빼면 A가 정해지지 않음: A+C=6만
assert len({av_ - 3 for av_ in [1, 2, 4, 5]}) == 4
abl('(2) ∫_a^0 f = 2∫_b^c f', '필요(없으면 A+C=6만, ∫_a^b f=A-3 미정)')
# 최고차 양수: 음수이면 부호 배열 음·양·음 → ∫f=-B → -A+B-C = -B, B=-3 모순(값 없음)
assert sp.solve([sp.Eq(A + C, 2 * B), sp.Eq(-(A - B + C), 3)], [B, C], dict=True) == []
abl('최고차항의 계수가 양수', '필요(음수이면 ∫f=-B<0이라 3과 모순)')

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v_) for v_ in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 J6)' and S1['key'] == 'J6' and S1['bunseok'] is False
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '넓이', '둘러싸인', '그림']: assert bad_w not in txt, bad_w
flds = [bd] + [q_[0] for q_ in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and 'style=' not in bd and '\n' not in bd
# 머리 주석에 풀이 없음
head = [l_ for l_ in open(os.path.join(HERE, 'p7.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r'\d+B|A\+C|=\s*[0-9]|등차|부호', l_) for l_ in head), head
# 인쇄 N제 J6 37–42와 다름: 같은 조건·묻는 값 조합 없음
nj = open('/home/user/Finale/output/N제/미적분1_기말_N제_07_정적분의활용.md').read()
sec = nj[nj.index('## J6 '):nj.index('## J7 ')]
assert 'dx=3' not in sec.replace(' ', '') and '2\\int_b^c' not in sec and '2\\int_b^cf' not in sec
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert r'\int_a^0 f(x)\,dx=2\int_b^c' not in t_, fn
# 다른 parts 파일이 있으면 장치 겹침 확인(서2 I70: 칸마다 |f| 부호 고르기)
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}; exec(open(os.path.join(HERE, fn)).read(), o)
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = it['body'] + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(v_ for _, v_ in (it.get('cond') or []))
            assert '등차수열' not in b_ or '|f(x)|' not in b_, (fn, k_)
            if '|f(x)|' in b_ and r'\int' in b_: print(f'참고: {fn} {k_}번에도 |f| 정적분(장치 확인)')
print('ALL OK')
