# -*- coding: utf-8 -*-
# 서답형1 (자체, D13 방향) 검증 · author='claude'
import sympy as sp, os, sys, re
x, a, b, c, t = sp.symbols('x a b c t', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

def dec_ok(fp, lo, hi, n=400):
    """열린구간 (lo, hi)에서 f'(x)<=0 인지 촘촘히 확인(이차식이라 양 끝 포함 검사와 같음)"""
    return all(fp.subs(x, lo + sp.Rational(i, n) * (hi - lo)) <= 0 for i in range(1, n))

# --- 원문 D13: A(1,5), B(2,0), (-1,1)에서 감소, f(0)의 최솟값 62/5 -> 67
G = x**3 + a * x**2 + b * x + c
so = sp.solve([G.subs(x, 1) - 5, G.subs(x, 2)], [b, c])
go = G.subs(so); gp = sp.diff(go, x)
amin = sp.solve(gp.subs(x, -1), a)[0]; assert amin == sp.Rational(-9, 5)
assert sp.expand(gp.subs(x, 1)).subs(a, amin) <= 0
v = go.subs(x, 0).subs(a, amin); assert v == sp.Rational(62, 5) and 62 + 5 == 67
assert F.I['D13'][2] == '67'
print('D13 원문 OK: 67')

# --- S1 본문
bd = S1['body']
assert r'\mathrm{A}(-1,\,2)' in bd and r'\mathrm{B}(3,\,2)' in bd and '최고차항의 계수가 \\(1\\)' in bd
assert r'열린구간 \((1,\,3)\)에서 감소' in S1['subs'][1][0] and r"f'(1)" in S1['subs'][0][0] and r'f(0)\)의 최솟값' in S1['subs'][1][0]
s = sp.solve([G.subs(x, -1) - 2, G.subs(x, 3) - 2], [b, c])
assert sp.expand(s[b] - (-2 * a - 7)) == 0 and sp.expand(s[c] - (-3 * a - 4)) == 0
f = sp.expand(G.subs(s)); fp = sp.diff(f, x)
v1 = sp.expand(fp.subs(x, 1)); assert v1 == -4 and not v1.has(a)        # (1) a와 관계없이 -4
# (2) 감소 조건 <=> f'(1)<=0, f'(3)<=0 (아래로 볼록) <=> a<=-5
assert sp.expand(fp.subs(x, 3)) == 4 * a + 20
for av in [sp.Rational(k_, 4) for k_ in range(-60, 21)]:
    assert dec_ok(fp.subs(a, av), 1, 3) == (av <= -5), av
# f(0) = -3a-4 은 a에 대해 감소 -> a=-5에서 최소 11
f0 = f.subs(x, 0); assert sp.expand(f0 - (-3 * a - 4)) == 0
ans2 = f0.subs(a, -5); assert ans2 == 11
fa = f.subs(a, -5); assert sp.expand(fa - (x**3 - 5 * x**2 + 3 * x + 11)) == 0
assert fa.subs(x, -1) == 2 and fa.subs(x, 3) == 2 and sp.factor(sp.diff(fa, x)) == (x - 3) * (3 * x - 1)
# 같은 답을 인수 꼴로: f(x)-2=(x+1)(x-3)(x-k)
k = sp.symbols('k'); h = sp.expand((x + 1) * (x - 3) * (x - k) + 2)
assert sp.diff(h, x).subs(x, 1) == -4
kk = sp.solve(sp.diff(h, x).subs(x, 3), k); assert kk == [3]                  # 경계: f'(3)=0
assert sp.expand(h.subs(k, 3) - fa) == 0 and h.subs(k, 3).subs(x, 0) == 11
print('S1 (1) OK: -4 / (2) OK: 11')
assert S1['ans'] == [r'(1) \(-4\)', r'(2) \(11\)']

# 정답이 본문 수와 겹치지 않음, (2) != (1)
txt = bd + ''.join(q_[0] for q_ in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'<[^>]+>', '', txt)))
assert nums == {'0', '1', '2', '3'}, nums
for vv in ['4', '11']: assert vv not in nums, vv
assert -4 != 11

# 오답 값
bw = sp.solve(26 + 8 * a + 4 * b, b)[0]; assert sp.expand(3 + 2 * a + bw) == sp.Rational(-7, 2)
vert = sp.simplify(fp.subs(x, -a / 3)); assert sp.expand(vert + (a**2 + 6 * a + 21) / 3) == 0
assert sp.discriminant(a**2 + 6 * a + 21, a) < 0                              # 꼭짓점만 보면 제한 없음
assert (3 * a + 4).subs(a, -5) == -11                                           # c 부호 실수
for w in [r'-\dfrac72', r'a\ge-5', r'\(11\)', r'-\dfrac{a^2+6a+21}3', r'c=3a+4', r'\(-11\)']: assert w in S1['wrong'], w
print('오답 OK: -7/2, a>=-5, 꼭짓점, -11')

# 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
assert sp.limit(f0, a, sp.oo) == -sp.oo
abl('열린구간 (1,3)에서 감소', '필요(빼면 f(0)=-3a-4가 한없이 작아져 최솟값 없음)')
s_noA = sp.solve([G.subs(x, 3) - 2], [c]); f_noA = G.subs(s_noA)
assert len(sp.expand(f_noA).free_symbols - {x}) == 2
abl('점 A를 지남', '필요(빼면 미지수 a, b가 남아 f(0)의 최솟값이 정해지지 않음: b가 자유)')
# 점 A의 높이를 바꾸면 f'(1)이 a에 따라 달라짐 -> (1)이 정해지지 않음
s2 = sp.solve([G.subs(x, -1) - 5, G.subs(x, 3) - 2], [b, c])
assert sp.expand(sp.diff(G.subs(s2), x).subs(x, 1)) != -4
abl('두 점의 높이가 같음', "필요(높이가 다르면 f'(1)의 값과 (2)의 답이 바뀜)")
# 구간 (1,3) 대신 원문 (-1,1)이면 답이 다름
assert sp.solve(fp.subs(x, -1), a) == [-1] and sp.expand(fp.subs(x, 1)) == -4
abl('구간 끝 1', "필요(왼쪽 끝 판정이 (1)로 끝남; 구간을 옮기면 다른 부등식)")

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v_) for v_ in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 D13)' and S1['key'] == 'D13' and S1['bunseok'] is False
for bad_w in ['이러한', '이와 같은', '오직 하나']: assert bad_w not in txt, bad_w
flds = [bd] + [q_[0] for q_ in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and 'style' not in bd and '\n' not in bd
# 서답형2(I63 적분함수)·4번(I58 부정적분) 소재와 겹치지 않음
for kw in ['넓이', '정적분', r'\int', '부정적분', '그림', '극값', '극대', '극소', '실근', '개수', '만나', '접']: assert kw not in txt, kw
for bad in ['D33', 'D34', 'D37', 'D39', 'D41', 'D49', 'D50', 'D51', 'D52', 'D57', 'D58', 'D60', 'D63', 'D65', 'D67', 'D68', 'M65']:
    assert bad not in S1['note'] + S1['precedent'] + S1['key'] + S1['var'], bad
# 인쇄 N제: 같은 두 점·구간 없음
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert not re.search(r'A\}\(-1,\\,2\).{0,40}B\}\(3,\\,2\)', t_), fn
        assert r'열린구간 \((1,\,3)\)에서 감소' not in t_ or 'B}(3,\\,2)' not in t_, fn
# 다른 parts 파일이 있으면 겹침 확인
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}; exec(open(os.path.join(HERE, fn)).read(), o)
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = it['body'] + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(v_ for _, v_ in (it.get('cond') or []))
            assert not (r'\mathrm{A}(-1,\,2)' in b_ and r'\mathrm{B}(3,\,2)' in b_), (fn, k_)
            if '감소' in b_ and '열린구간' in b_: print(f'참고: {fn} {k_}번에도 열린구간 감소가 있음(장치 확인)')
print('ALL OK')
