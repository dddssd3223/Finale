# -*- coding: utf-8 -*-
# 서답형1 (자체, 가장 가까운 원문 D11 · 재출제) 검증 · author='claude'
import sympy as sp, os, sys, re
x, a = sp.symbols('x a', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

def dec_ok(fp, lo=-20, hi=20, n=800):
    """f'(x)<=0 를 넓은 구간에서 촘촘히 확인 + 이차식 최댓값(꼭짓점)으로 확정"""
    c2 = sp.Poly(fp, x).all_coeffs()
    assert c2[0] < 0
    vx = -c2[1] / (2 * c2[0])
    return fp.subs(x, vx) <= 0 and all(fp.subs(x, lo + sp.Rational(i, n) * (hi - lo)) <= 0 for i in range(0, n + 1, 40))

# --- 원문 D11: x^3+ax^2+(2a+7/3)x-5 증가하는 정수 a의 개수 = 9 (④)
go = x**3 + a * x**2 + (2 * a + sp.Rational(7, 3)) * x - 5
d4 = sp.expand(a**2 - 3 * (2 * a + sp.Rational(7, 3)))
assert sp.factor(d4) == (a - 7) * (a + 1)
cnt = [k_ for k_ in range(-30, 31) if d4.subs(a, k_) <= 0]
assert len(cnt) == 9 and F.I['D11'][2] == '④' and F.I['D11'][1][3] == '9'
print('D11 원문 OK: 9')

# --- S1 본문
bd = S1['body']
assert r'f(x)=-x^3+ax^2-(a+6)x+2' in bd
assert '실수 전체의 집합에서 감소하도록' in S1['subs'][0][0] and r'f(2)\)의 최솟값' in S1['subs'][1][0]
f = -x**3 + a * x**2 - (a + 6) * x + 2
fp = sp.diff(f, x)
assert sp.expand(fp - (-3 * x**2 + 2 * a * x - (a + 6))) == 0
D4 = sp.expand(a**2 - 3 * (a + 6)); assert sp.factor(D4) == (a - 6) * (a + 3)
# (1) 감소 <=> -3<=a<=6 (전수: 1/4 간격)
for av in [sp.Rational(k_, 4) for k_ in range(-60, 61)]:
    assert dec_ok(fp.subs(a, av)) == (-3 <= av <= 6), av
# 경계에서도 감소(f'=-3(x∓..)^2, 한 점에서만 0)
assert sp.factor(fp.subs(a, -3)) == -3 * (x + 1)**2 and sp.factor(fp.subs(a, 6)) == -3 * (x - 2)**2
print('S1 (1) OK: -3<=a<=6')
# (2) f(2)=2a-18, a=-3에서 최소 -24
f2 = sp.expand(f.subs(x, 2)); assert f2 == 2 * a - 18
vals = [f2.subs(a, sp.Rational(k_, 4)) for k_ in range(-12, 25)]
assert min(vals) == -24 and f2.subs(a, -3) == -24
ans2 = -24
print('S1 (2) OK: -24')
assert S1['ans'] == [r'(1) \(-3\le a\le6\)', r'(2) \(-24\)']

# 정답이 본문 수와 겹치지 않음, (2) != (1)의 끝값
txt = bd + ''.join(q_[0] for q_ in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'<[^>]+>', '', txt)))
assert nums == {'2', '3', '6'}, nums
assert '24' not in nums and ans2 not in (-3, 6)

# 오답 값
d4w = sp.expand(a**2 - (a + 6)); assert sp.factor(d4w) == (a - 3) * (a + 2)          # 3 빠뜨림
assert f2.subs(a, -2) == -22
assert f2.subs(a, 6) == -6                                                           # 큰 끝 대입 = 최댓값
assert sp.solve_univariate_inequality(D4 >= 0, a) is not None and sp.limit(f2, a, -sp.oo) == -sp.oo   # 부등호 방향 뒤집으면 최솟값 없음
for w in [r'-3&lt;a&lt;6', r'-2\le a\le3', r'\(-22\)', r'a\le-3\) 또는 \(a\ge6', r'\(-6\)']: assert w in S1['wrong'], w
print('오답 OK: -3<a<6, -2<=a<=3 → -22, 방향 뒤집음 → 없음, -6')

# 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
assert sp.limit(f2, a, -sp.oo) == -sp.oo
abl('실수 전체의 집합에서 감소', '필요(빼면 f(2)=2a-18이 한없이 작아져 최솟값 없음)')
# 일차항 계수의 a를 상수로 바꾸면 범위가 a에 대한 다른 식
D4c = sp.expand(a**2 - 3 * 6); assert sp.solve(D4c, a) != [-3, 6]
abl('일차항 계수 -(a+6)', '필요(a를 빼면 범위가 -√18<=a<=√18로 바뀌고 (2)의 답도 바뀜)')
# 최고차항 부호: +x^3이면 감소 불가능
fq = x**3 + a * x**2 - (a + 6) * x + 2
assert sp.Poly(sp.diff(fq, x), x).all_coeffs()[0] > 0
abl('최고차항의 계수 -1', '필요(+1이면 감소하는 a가 없음)')

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v_) for v_ in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 D11)' and S1['key'] == 'D11' and S1['bunseok'] is False
for bad_w in ['이러한', '이와 같은', '오직 하나']: assert bad_w not in txt, bad_w
flds = [bd] + [q_[0] for q_ in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and 'style' not in bd and '\n' not in bd
# 척도 문자 없음: a는 (1)의 범위·(2)의 최솟값을 실제로 정함
assert f2.has(a) and D4.has(a)
# 소재: 넓이·적분·접선·실근 개수·|f|·수평선 없음
for kw in ['넓이', '정적분', r'\int', '부정적분', '그림', '접선', '접하', '실근', '개수', '만나', '|', '역함수']: assert kw not in txt, kw
for bad in ['D33', 'D34', 'D37', 'D39', 'D41', 'D49', 'D50', 'D51', 'D52', 'D57', 'D58', 'D60', 'D63', 'D65', 'D67', 'D68', 'M65']:
    assert not re.search(bad + r'(?!\d)', S1['note'] + S1['precedent'] + S1['key'] + S1['var']), bad
# 앞 회차 D11 서1(10회)과 다름
o10 = {}; exec(open(os.path.join(HERE, '..', '..', '10회', 'parts', 'p7.py')).read(), o10)
b10 = o10['SITEMS']['S1']['body'] + ''.join(q_[0] for q_ in o10['SITEMS']['S1']['subs'])
assert '감소' not in b10 and '최솟값' not in b10 and '접' in b10
# 인쇄 N제: 같은 함수·같은 감소 조건 문항 없음
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert '-x^3+ax^2-(a+6)x' not in t_, fn
        assert not re.search(r'\(a\+6\)x\+2', t_), fn
# 다른 parts 파일이 있으면 장치 겹침 확인
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}; exec(open(os.path.join(HERE, fn)).read(), o)
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = it['body'] + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(v_ for _, v_ in (it.get('cond') or []))
            assert r'-x^3+ax^2-(a+6)x' not in b_, (fn, k_)
            if '실수 전체의 집합에서 감소' in b_: print(f'주의: {fn} {k_}번에도 실수 전체 감소 조건(장치 확인)')
            if ('역함수' in b_ or '실수 전체의 집합에서 증가' in b_) and k_ not in ('S1',):
                print(f'참고: {fn} {k_}번은 단조 조건(판별식 뿌리 공유, 묻는 대상 확인)')
print('ALL OK')
