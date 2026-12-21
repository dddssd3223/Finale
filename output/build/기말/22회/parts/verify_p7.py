# -*- coding: utf-8 -*-
# 22회 서답형1 (자체, 가장 가까운 원문 D11 · 재출제판) 검증 · author='claude'
import sympy as sp, os, sys, re
x, a = sp.symbols('x a', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F


def inc_ok(fp):
    """이차식 fp(최고차 양수)가 모든 실수에서 0 이상인지: 꼭짓점 값으로 판정"""
    c = sp.Poly(fp, x).all_coeffs(); assert c[0] > 0
    return fp.subs(x, -c[1] / (2 * c[0])) >= 0


# --- 원문 D11: 정수 a의 개수 9 (④)
d4 = sp.expand(a**2 - 3 * (2 * a + R(7, 3)))
assert sp.factor(d4) == (a - 7) * (a + 1)
assert len([k_ for k_ in range(-30, 31) if d4.subs(a, k_) <= 0]) == 9
assert F.I['D11'][2] == '④' and F.I['D11'][1][3] == '9'
print('D11 원문 OK: 9')

# --- 본문
bd = S1['body']; q1, q2 = S1['subs'][0][0], S1['subs'][1][0]
assert r'f(x)=2x^3-3ax^2+6(a+15)x+1' in bd
assert r'\(a=-8\)일 때' in q1 and '감소하는 구간' in q1
assert '실수 전체의 집합에서 증가하도록' in q2 and '최댓값' in q2
f = 2 * x**3 - 3 * a * x**2 + 6 * (a + 15) * x + 1
fp = sp.diff(f, x)
assert sp.expand(fp - 6 * (x**2 - a * x + a + 15)) == 0

# (1) a=-8: 감소 구간 [-7, -1]
f1 = sp.expand(f.subs(a, -8)); assert f1 == 2 * x**3 + 24 * x**2 + 42 * x + 1
fp1 = sp.diff(f1, x); assert sp.expand(fp1 - 6 * (x + 1) * (x + 7)) == 0 and sp.solve(fp1, x) == [-7, -1]
sol1 = sp.solve_univariate_inequality(fp1 <= 0, x, relational=False)
assert sol1 == sp.Interval(-7, -1)
# 실제로 감소: 구간 안에서 함숫값이 줄고, 밖에서는 늘어남
pts_ = [R(i, 4) for i in range(-28, -3)]
assert all(f1.subs(x, pts_[i]) > f1.subs(x, pts_[i + 1]) for i in range(len(pts_) - 1))
assert f1.subs(x, -8) < f1.subs(x, -7) and f1.subs(x, -1) < f1.subs(x, 0)
print('S1 (1) OK: [-7, -1]')

# (2) 증가 <=> -6<=a<=10 (전수 1/4 간격) → 최댓값 10
D = sp.expand(sp.discriminant(x**2 - a * x + a + 15, x)); assert sp.factor(D) == (a - 10) * (a + 6)
grid = [R(k_, 4) for k_ in range(-80, 81)]
for av in grid: assert inc_ok(fp.subs(a, av)) == (-6 <= av <= 10), av
ok = [av for av in grid if inc_ok(fp.subs(a, av))]
assert max(ok) == 10 and min(ok) == -6
assert sp.expand(fp.subs(a, 10) - 6 * (x - 5)**2) == 0 and sp.expand(fp.subs(a, -6) - 6 * (x + 3)**2) == 0   # 경계에서도 증가
assert not inc_ok(fp.subs(a, 10 + R(1, 1000)))
ans2 = 10
print('S1 (2) OK: -6<=a<=10, 최댓값 10')
assert S1['ans'] == [r'(1) \([-7,\ -1]\)', r'(2) \(10\)']
# (1)에서 준 a=-8은 (2)의 범위 밖(감소 구간이 실제로 생김)
assert not (-6 <= -8 <= 10)

# 정답이 본문 수와 겹치지 않음
txt = bd + q1 + q2
nums = set(re.findall(r'\d+', re.sub(r'<[^>]+>', '', txt)))
assert nums == {'1', '2', '3', '6', '8', '15'}, nums
assert str(ans2) not in nums and '7' not in nums

# 오답 값
assert 6 * (-8) + 15 == -33
for w in [r'x\le-7', r'6x^2+48x-33', r'-6&lt;a&lt;10', r'\(9\)', r'a\le-6\) 또는 \(a\ge10', r'\(-6\)']:
    assert w in S1['wrong'], w
print('오답 OK')


# 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
fpa = sp.factor(fp.subs(a, 0)); assert sp.discriminant(sp.expand(fp.subs(a, 0)), x) < 0
abl('(1)의 a=-8', '필요(a=0이면 감소하는 구간이 없고, a가 없으면 구간이 a의 식)')
assert max(grid) > 10 and all(sp.degree(fp.subs(a, av), x) == 2 for av in grid[:3])
abl('(2)의 실수 전체의 집합에서 증가', '필요(빼면 a에 제한이 없어 최댓값 없음)')
Dc = sp.expand(sp.discriminant(x**2 - a * x + 15, x)); assert sp.solve(Dc, a) != [-6, 10]
abl('일차항 계수 6(a+15)의 a', f'필요(a를 빼면 범위 끝이 {sp.solve(Dc, a)}로 바뀜)')
assert sp.Poly(-fp, x).all_coeffs()[0] < 0
abl('최고차항의 계수 양수', '필요(음수이면 증가하는 a가 없음)')

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v_) for v_ in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 D11)' and S1['key'] == 'D11' and S1['bunseok'] is False
for bad_w in ['이러한', '이와 같은', '오직', '의 합', '값의 곱']: assert bad_w not in txt, bad_w
flds = [bd, q1, q2] + S1['rubric'] + S1['sol'] + [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and 'style' not in bd and '\n' not in bd
# 척도 문자 없음: a는 (1)에서 값이 주어지고 (2)에서 범위가 정해짐
assert D.has(a)
# 소재: 넓이·적분·접선·실근 개수·|f|·역함수 없음
for kw in ['넓이', '정적분', r'\int', '부정적분', '그림', '접선', '접하', '실근', '개수', '만나', '|', '역함수', '극값', '극댓값', '극솟값']:
    assert kw not in txt, kw
# 이전 판·10회 서1과 다름
for pth in (os.path.join(HERE, '..', 'parts_opus', 'p7.py'), os.path.join(HERE, '..', '..', '10회', 'parts', 'p7.py')):
    o = {}; exec(open(pth).read(), o); it = o['SITEMS']['S1']
    bo = it['body'] + ''.join(q_[0] for q_ in it['subs'])
    assert '2x^3-3ax^2' not in bo and '감소하는 구간' not in bo and '최댓값' not in bo
    assert it['ans'] != S1['ans']
print('이전 판(22회 Opus판)·10회 서1과 함수·묻는 값 다름')
# 인쇄 N제: 같은 함수 없음
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert '2x^3-3ax^2+6(a+15)x' not in t_ and '(a+15)x' not in t_, fn
# 서답형2(p7b.py)와 장치·답 대조
p7b = os.path.join(HERE, 'p7b.py')
if os.path.exists(p7b):
    o = {}; exec(open(p7b).read(), o); it = o['SITEMS']['S2']
    b2 = it['body'] + ''.join(q_[0] for q_ in it['subs'])
    assert '감소' not in b2 and '증가' not in b2 and '판별식' not in ''.join(it['sol'])
    n2 = {v for a_ in it['ans'] for mm in re.findall(r'\\\((.*?)\\\)', a_) for v in re.findall(r'-?\d+', mm)}
    assert str(ans2) not in n2, n2
    print('서답형2와 장치(증가·감소, 판별식)·답 겹치지 않음')
# 다른 parts 파일이 있으면 단조 조건 겹침 알림
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn not in ('p7.py', 'p7b.py'):
        o = {}; exec(open(os.path.join(HERE, fn)).read(), o)
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = it['body'] + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(v_ for _, v_ in (it.get('cond') or []))
            if '역함수' in b_ or '실수 전체의 집합에서 증가' in b_ or '실수 전체의 집합에서 감소' in b_ or '감소하는 구간' in b_:
                print(f'참고: {fn} {k_}번에 단조 조건(장치·묻는 대상 확인): {b_[:120]}')
print('ALL OK')
