# -*- coding: utf-8 -*-
# 24회 서답형1 재출제판 (자체, 가장 가까운 원문 D16) 검증 · author='claude'
import sympy as sp, os, sys, re
x, a = sp.symbols('x a', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F


def dec_on(fp, lo, hi):
    """열린구간 (lo, hi)에서 f'(x) <= 0 (다항식이라 고립 영점 허용)"""
    return sp.maximum(fp, x, sp.Interval(lo, hi)) <= 0


def inc_on(fp, lo, hi):
    return sp.minimum(fp, x, sp.Interval(lo, hi)) >= 0


# ---------- 원문 D16 직접 풀이: 정수 계수 전수 → 최솟값 22 (표기 정답 ② 24와 불일치)
body_o, ch_o, ans_o, _ = F.I['D16']
assert ch_o == ['22', '24', '26', '28', '30'] and ans_o == '②'
vals = []
for A in range(-6, 13):
    for B in range(-40, 16):
        fp = 3 * x**2 + 2 * A * x + B
        if dec_on(fp, -2, 1) and inc_on(fp, 1, 2):
            fo = x**3 + A * x**2 + B * x
            vals.append((fo.subs(x, 3) - fo.subs(x, 2), A, B))
mo = min(vals)
assert mo[0] == 22 and (mo[1], mo[2]) == (2, -7), mo
assert all(v[2] == -3 - 2 * v[1] for v in vals) and all(v[0] == 16 + 3 * v[1] for v in vals)
assert 24 not in {v[0] for v in vals}
print('D16 원문 직접 풀이: 최솟값 22(①), 표기 정답 ②(24)는 나올 수 없는 값 → 원문 표기 오류 확인')

# ---------- S1 본문
bd = S1['body']; q1, q2 = S1['subs'][0][0], S1['subs'][1][0]
assert r'f(x)=x^3+ax^2-(2a+3)x' in bd
assert r'\(a=3\)일 때' in q1 and '극솟값을 구하시오' in q1
assert r'열린구간 \((-7,\ 1)\)에서 감소하도록 하는 \(a\)의 최솟값' in q2
f = x**3 + a * x**2 - (2 * a + 3) * x
fp = sp.diff(f, x)
assert sp.expand(fp - (x - 1) * (3 * x + 2 * a + 3)) == 0

# (1) a=3: 극솟값
f3 = f.subs(a, 3); d3 = sp.diff(f3, x)
assert sp.expand(d3 - 3 * (x + 3) * (x - 1)) == 0
assert d3.subs(x, R(1, 2)) < 0 and d3.subs(x, 2) > 0 and d3.subs(x, -4) > 0      # x=1 극소, x=-3 극대
A1 = f3.subs(x, 1); assert A1 == -5 and f3.subs(x, -3) == 27
print('S1 (1) OK: a=3, 극솟값 -5 (극댓값 27)')

# (2) (-7,1)에서 감소 ⇔ a >= 9 (격자 전수)
grid = [R(i, 4) for i in range(-60, 121)]                    # a in [-15, 30]
ok = [av for av in grid if dec_on(fp.subs(a, av), -7, 1)]
assert ok == [av for av in grid if av >= 9], ok[:3]
assert sp.solve(sp.Eq(-(2 * a + 3) / 3, -7), a) == [9]
assert sp.expand(fp.subs(x, -7) - (144 - 16 * a)) == 0       # 동등 풀이 f'(-7)<=0
A2 = min(ok); assert A2 == 9
assert sp.expand(fp.subs(a, 9) - 3 * (x + 7) * (x - 1)) == 0
# 감소의 정의로 직접 확인(a=9: 감소, a=35/4: 구간 안에서 증가하는 곳이 있음)
fa9 = f.subs(a, 9); pts = [R(-7) + R(8 * i, 200) for i in range(1, 200)]
assert all(fa9.subs(x, pts[i]) > fa9.subs(x, pts[i + 1]) for i in range(len(pts) - 1))
fb = f.subs(a, R(35, 4)); assert any(fb.subs(x, pts[i]) < fb.subs(x, pts[i + 1]) for i in range(len(pts) - 1))
print('S1 (2) OK: a>=9, 최솟값 9')


def nums_of(s_): return [sp.Rational(v) for v in re.findall(r'-?\d+', ''.join(re.findall(r'\\\((.*?)\\\)', s_)))]
assert nums_of(S1['ans'][0]) == [A1] and nums_of(S1['ans'][1]) == [A2]

# 정답이 본문 수와 겹치지 않음, (2) != (1), (1)의 a는 (2)의 범위 밖
txt = bd + q1 + q2
nums = set(re.findall(r'\d+', re.sub(r'<[^>]+>', '', txt)))
assert nums == {'1', '2', '3', '7'}, nums
assert str(abs(A1)) not in nums and str(A2) not in nums and A1 != A2 and 3 < A2

# 오답 값
assert f3.subs(x, -3) == 27 and d3.subs(x, 1) == 0
assert sp.solve(sp.Eq(-(2 * a + 3) / 3, 1), a) == [-3]        # 다른 근 < 1 ⇔ a > -3
for w in [r'\(f(-3)=27\)', '최솟값 없음', r'a&gt;-3', r'f(3)-f(2)']: assert w in S1['wrong'], w
print('오답 OK: 27, 최솟값 없음(등호·방향·a>-3)')

# 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
assert len({f.subs(a, av).subs(x, 1) for av in [0, 3, 6]}) == 3
abl('(1)의 a=3', '필요(없으면 극솟값이 a에 따라 다름)')
assert sp.solve(sp.Eq(-(2 * a + 3) / 3, -5), a) == [6]
abl('(2) 왼끝 -7', '필요(-5이면 답 6)')
ok_r = [av for av in grid if dec_on(fp.subs(a, av), 0, 1)]; assert min(ok_r) == R(-3, 2)
abl('(2) 감소 구간', '필요(구간이 (0,1)이면 답 -3/2, 구간이 없으면 정해지지 않음)')

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts_ = [[int(v_) for v_ in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts_] == [5, 5], pts_
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 D16)' and S1['key'] == 'D16' and S1['bunseok'] is False
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값']: assert bad_w not in txt, bad_w
flds = [bd, q1, q2] + S1['rubric'] + S1['sol'] + [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and 'style' not in bd and '\n' not in bd
# 머리 주석에 풀이 없음
head = [l_ for l_ in open(os.path.join(HERE, 'p7.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r'-5|9|a\s*>=|a\\ge|\(x-1\)|\(x\+7\)', l_) for l_ in head), head
# 소재: 넓이·적분·접선·실근 개수·수직선 운동·절댓값 없음
for kw in ['넓이', '정적분', r'\int', '접선', '접하', '실근', '개수', '만나', '속도', '위치', '|', '정수']: assert kw not in txt, kw
# Opus판·앞 회차 같은 키와 설정·묻는 값이 다름
op = {}; exec(open(os.path.join(HERE, '..', 'parts_opus', 'p7.py')).read(), op)
so = op['SITEMS']['S1']; bo = so['body'] + ''.join(q_[0] for q_ in so['subs'])
assert 'x^3+ax^2+bx+4' in bo and '극솟값을 갖는다' in bo and '극솟값의 최댓값' in bo
assert 'bx' not in txt and '극솟값을 갖는다' not in txt and '최댓값' not in txt and '식으로' not in txt
assert not ({A1, A2} & {sp.Integer(-23)})
o14 = {}; exec(open(os.path.join(HERE, '..', '..', '14회', 'parts', 'p7.py')).read(), o14)
s14 = o14['SITEMS']['S1']; b14 = s14['body'] + ''.join(q_[0] for q_ in s14['subs']) + ''.join(v for _, v in s14['cond'])
assert 'f(4)-f(2)' in b14 and 'f(4)-f(2)' not in txt and 'f(3)-f(2)' not in txt and '증가' not in txt
o6 = {}; exec(open(os.path.join(HERE, '..', '..', '6회', 'parts', 'p2.py')).read(), o6)
b6 = o6['ITEMS'][8]['body']; assert 'f(3)-f(2)' in b6 and '정수' in b6
# 인쇄 N제: 같은 함수 없음
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert 'x^3+ax^2-(2a+3)x' not in t_ and 'ax^2-(2a+3)x' not in t_, fn
# 다른 parts 파일이 있으면 장치·답 겹침 확인
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}; exec(open(os.path.join(HERE, fn)).read(), o)
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = it['body'] + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(v_ for _, v_ in (it.get('cond') or []))
            assert 'ax^2-(2a+3)x' not in b_, (fn, k_)
            if '에서 감소하도록' in b_ or ('열린구간' in b_ and '감소' in b_): print(f'참고: {fn} {k_}번에도 구간 감소 조건(장치 확인)')
print('ALL OK')
