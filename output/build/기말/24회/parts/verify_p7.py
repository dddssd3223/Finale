# -*- coding: utf-8 -*-
# 서답형1 (자체, 가장 가까운 원문 D16 · 재출제) 검증 · author='claude'
import sympy as sp, os, sys, re
x, a, b = sp.symbols('x a b', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F


def dec_on(fp, lo, hi):
    """열린구간 (lo, hi)에서 f'(x) <= 0 (다항식이라 고립 영점 허용): 닫힌구간 최댓값 정확 계산"""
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
assert all(v[2] == -3 - 2 * v[1] for v in vals)            # 경계 f'(1)=0 강제
assert all(v[0] == 16 + 3 * v[1] for v in vals)
assert 24 not in {v[0] for v in vals}                        # 24는 나올 수 없는 값
assert 41 / 2 != 22 and (sp.Rational(23, 2) + R(9, 2) * 2) == R(41, 2)   # 정수 조건 놓치면 r=-2 → 41/2
print('D16 원문 직접 풀이: 최솟값 22(①), 표기 정답 ②(24)는 16+3a로 나올 수 없음 → 원문 표기 오류 확인')

# ---------- S1 본문
bd = S1['body']
assert r'f(x)=x^3+ax^2+bx+4' in bd and r'\(x=3\)에서 극솟값을 갖는다' in bd
assert '극솟값을 \\(a\\)에 대한 식으로' in S1['subs'][0][0]
assert r'열린구간 \((-1,\ 3)\)에서 감소할 때' in S1['subs'][1][0] and '극솟값의 최댓값' in S1['subs'][1][0]
f = x**3 + a * x**2 + b * x + 4
fp = sp.diff(f, x)
bs = sp.solve(sp.Eq(fp.subs(x, 3), 0), b); assert bs == [-6 * a - 27]
fa = f.subs(b, -6 * a - 27); fpa = sp.diff(fa, x)
assert sp.expand(fpa - (x - 3) * (3 * x + 2 * a + 9)) == 0

# (1) 극솟값 = f(3) (x=3이 극소 ⇔ 다른 근 < 3 ⇔ a > -9)
A1 = sp.expand(fa.subs(x, 3)); assert A1 == -9 * a - 50
for av in [R(-17, 2), R(-3), R(0), R(5, 2), R(10)]:
    ff = fa.subs(a, av); d = sp.diff(ff, x)
    assert d.subs(x, 3) == 0 and d.subs(x, R(299, 100)) < 0 and d.subs(x, R(301, 100)) > 0     # 극소
for av in [R(-9), R(-10)]:
    d = fpa.subs(a, av)
    assert not (d.subs(x, R(299, 100)) < 0 and d.subs(x, R(301, 100)) > 0)                 # a<=-9이면 x=3은 극소가 아님
print('S1 (1) OK: 극솟값 = -9a-50 (a>-9)')

# (2) (-1,3)에서 감소 ⇔ a >= -3 (격자 전수)
grid = [R(i, 4) for i in range(-35, 61)]                     # a in (-9, 15]
ok = [av for av in grid if dec_on(fpa.subs(a, av), -1, 3)]
assert ok == [av for av in grid if av >= -3], ok[:3]
assert sp.solve(sp.Eq(-(2 * a + 9) / 3, -1), a) == [-3]
assert sp.expand(fpa.subs(x, -1) - (-8 * a - 24)) == 0      # 동등 풀이 f'(-1)<=0
A2 = max(A1.subs(a, av) for av in ok); assert A2 == -23
f_star = sp.expand(fa.subs(a, -3)); assert f_star == x**3 - 3 * x**2 - 9 * x + 4
assert sp.expand(sp.diff(f_star, x) - 3 * (x - 3) * (x + 1)) == 0 and f_star.subs(x, 3) == -23
print('S1 (2) OK: a>=-3, 최댓값 -23 (a=-3)')


def nums_of(s_): return [sp.Rational(v) for v in re.findall(r'-?\d+', ''.join(re.findall(r'\\\((.*?)\\\)', s_)))]
assert sp.expand(sp.sympify(re.search(r'\\\((.*?)\\\)', S1['ans'][0]).group(1).replace('a', '*a'), locals={'a': a}) - A1) == 0
assert nums_of(S1['ans'][1]) == [A2]

# 정답이 본문 수와 겹치지 않음, (2) != (1)
txt = bd + ''.join(q_[0] for q_ in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'<[^>]+>', '', txt)))
assert nums == {'1', '2', '3', '4'}, nums
assert '23' not in nums and A2 != A1

# 오답 값
assert sp.expand(A1 - 4) == -9 * a - 54                                     # 상수항 누락
sup_no_dec = sp.limit(A1, a, -9, '+'); assert sup_no_dec == 31              # 감소 조건 없이 a>-9: 상한 31, 도달하지 않음
assert (x**3 - 3 * x**2 - 9 * x + 4).subs(x, 3) - (x**3 - 3 * x**2 - 9 * x + 4).subs(x, 2) == -5   # f(3)-f(2) 습관
for w in [r'-9a-54', '최댓값 없음', r'f(3)-f(2)']: assert w in S1['wrong'], w
print('오답 OK: -9a-54, 최댓값 없음, f(3)-f(2)')

# 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
# x=3에서 극소를 빼면 b가 a로 묶이지 않음: (1)이 정해지지 않음 (같은 a에서 b마다 극솟값이 다름)
g = x**3 + 2 * x**2 + b * x + 4
mins = set()
for bv in [-30, -20, -10]:
    rts = sorted(r for r in sp.solve(sp.diff(g.subs(b, bv), x), x) if r.is_real)
    mins.add(sp.nsimplify(g.subs(b, bv).subs(x, rts[-1])))
assert len(mins) == 3
abl("x=3에서 극소", '필요(없으면 a 하나로 극솟값이 정해지지 않음)')
# (2)의 감소 구간을 빼면 a>-9 전체 → 최댓값 없음
assert all(A1.subs(a, av) < 31 for av in grid if av > -9) and A1.subs(a, -9) == 31
abl('(2) 열린구간 (-1, 3)에서 감소', '필요(없으면 a>-9에서 극솟값 < 31, 최댓값 없음)')
# 감소 구간 왼끝 -1을 -2로 바꾸면 답이 바뀜(왼끝이 일함)
assert sp.solve(sp.Eq(-(2 * a + 9) / 3, -2), a) == [R(-3, 2)] and A1.subs(a, R(-3, 2)) != A2
abl('(2) 왼끝 -1', '필요(-2이면 a>=-3/2, 답 -73/2)')
# 상수항 4: 빼면 답 -27
assert A1.subs(a, -3) - 4 == -27
abl('상수항 4', '필요(없으면 (1) -9a-54, (2) -27)')

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v_) for v_ in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 D16)' and S1['key'] == 'D16' and S1['bunseok'] is False
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값']: assert bad_w not in txt, bad_w
flds = [bd] + [q_[0] for q_ in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and 'style' not in bd and '\n' not in bd
# 머리 주석에 풀이 없음
head = [l_ for l_ in open(os.path.join(HERE, 'p7.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r'23|a\s*>=|a\\ge|-3|50|\(x-3\)|\(x\+1\)', l_) for l_ in head), head
# 소재: 넓이·적분·접선·실근 개수·수직선 운동·절댓값 없음
for kw in ['넓이', '정적분', r'\int', '접선', '접하', '실근', '개수', '만나', '속도', '위치', '|', '정수']: assert kw not in txt, kw
for bad in ['D33', 'D34', 'D37', 'D39', 'D41', 'D49', 'D50', 'D51', 'D52', 'D57', 'D58', 'D60', 'D63', 'D65', 'D67', 'D68', 'M65']:
    assert not re.search(bad + r'(?!\d)', S1['note'] + S1['precedent'] + S1['key'] + S1['var']), bad
# 앞 회차 같은 키(6회 8번, 14회 S1)와 설정·묻는 값이 다름
o14 = {}; exec(open(os.path.join(HERE, '..', '..', '14회', 'parts', 'p7.py')).read(), o14)
s14 = o14['SITEMS']['S1']; b14 = s14['body'] + ''.join(q_[0] for q_ in s14['subs']) + ''.join(v for _, v in s14['cond'])
assert 'f(4)-f(2)' in b14 and '에 대한 식으로' in b14 and '극소' not in b14
assert '극솟값을 갖는다' in txt and 'f(4)-f(2)' not in txt and 'f(3)-f(2)' not in txt and '\\(b\\)를' not in txt
o6 = {}; exec(open(os.path.join(HERE, '..', '..', '6회', 'parts', 'p2.py')).read(), o6)
b6 = o6['ITEMS'][8]['body']; assert 'f(3)-f(2)' in b6 and '정수' in b6
# 인쇄 N제: 같은 함수·극솟값 문항 없음
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert 'x^3+ax^2+bx+4' not in t_, fn
# 다른 parts 파일이 있으면 장치 겹침 확인
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}; exec(open(os.path.join(HERE, fn)).read(), o)
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = it['body'] + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(v_ for _, v_ in (it.get('cond') or []))
            assert 'x^3+ax^2+bx+4' not in b_, (fn, k_)
            if '극솟값의 최댓값' in b_ or '극댓값의 최솟값' in b_: print(f'주의: {fn} {k_}번에도 극값의 극단(장치 확인)')
            if '에서 감소' in b_ and '극소' in b_: print(f'참고: {fn} {k_}번에 감소 구간+극소(장치 확인)')
print('ALL OK')
