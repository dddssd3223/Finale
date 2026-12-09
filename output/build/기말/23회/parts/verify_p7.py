# -*- coding: utf-8 -*-
# 서답형1 (자체, 가장 가까운 원문 D15 · 재출제) 검증 · author='claude'
import sympy as sp, os, sys, re
x, a = sp.symbols('x a', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']
assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F


from fractions import Fraction as Fr


def _fn(expr, av):
    """x에 대한 다항식(계수에 a)을 a=av로 고정해 Fraction 계산 함수로"""
    cs = [Fr(int(sp.Rational(c).p), int(sp.Rational(c).q)) for c in sp.Poly(sp.expand(expr.subs(a, av)), x).all_coeffs()]
    def f(xv):
        v = Fr(0)
        for c in cs: v = v * xv + c
        return v
    return f


def _vals(fr, fl, av, lo, hi, n):
    r_, l_ = _fn(fr, av), _fn(fl, av)
    av = Fr(int(sp.Rational(av).p), int(sp.Rational(av).q))
    pts = sorted(set([Fr(lo) + Fr(i, n) * (hi - lo) for i in range(n + 1)] + [av, av + Fr(1, 1000), av - Fr(1, 1000)]))
    return [r_(p) if p >= av else l_(p) for p in pts]


def monotone_dec(fr, fl, av, lo=-30, hi=30, n=1200):
    """조각 함수(x>=a: fr, x<a: fl)가 실수 전체에서 감소인지: 촘촘한 함숫값 비교(정확한 유리수)"""
    v = _vals(fr, fl, av, lo, hi, n)
    return all(v[i] > v[i + 1] for i in range(len(v) - 1))


def monotone_inc(fr, fl, av, lo=-30, hi=30, n=1200):
    v = _vals(fr, fl, av, lo, hi, n)
    return all(v[i] < v[i + 1] for i in range(len(v) - 1))


# --- 원문 D15: x^3+x^2+|x-a|+2 역함수 존재 a의 최댓값 = -1 (②)
o_r = x**3 + x**2 + (x - a) + 2; o_l = x**3 + x**2 - (x - a) + 2
assert sp.factor(sp.diff(o_l, x)) == (x + 1) * (3 * x - 1)
ok_o = [k_ for k_ in [R(i, 4) for i in range(-16, 9)] if monotone_inc(o_r.subs(a, k_), o_l.subs(a, k_), k_, -6, 6, 600)]
assert max(ok_o) == -1 and F.I['D15'][2] == '②' and F.I['D15'][1][1] == '-1'
print('D15 원문 OK: -1')

# --- S1 본문
bd = S1['body']
assert r'f(x)=-x^3+6x^2+15|x-a|' in bd
assert r'\(a=0\)일 때' in S1['subs'][0][0] and '극댓값' in S1['subs'][0][0]
assert '역함수가 존재하도록' in S1['subs'][1][0] and '최솟값' in S1['subs'][1][0]
fr = -x**3 + 6 * x**2 + 15 * (x - a)    # x>=a
fl = -x**3 + 6 * x**2 - 15 * (x - a)    # x<a
dr, dl = sp.diff(fr, x), sp.diff(fl, x)
assert sp.expand(dr + 3 * (x - 5) * (x + 1)) == 0
assert sp.expand(dl - (-3 * (x - 2)**2 - 3)) == 0     # 늘 음수

# (1) a=0: 극값 전수
f0r, f0l = fr.subs(a, 0), fl.subs(a, 0)
def f0(xv): return f0r.subs(x, xv) if xv >= 0 else f0l.subs(x, xv)
# 촘촘한 격자에서 국소 극대 찾기
grid = [R(i, 20) for i in range(-200, 401)]
vals = [f0(p) for p in grid]
locmax = [grid[i] for i in range(1, len(grid) - 1) if vals[i] > vals[i - 1] and vals[i] > vals[i + 1]]
locmin = [grid[i] for i in range(1, len(grid) - 1) if vals[i] < vals[i - 1] and vals[i] < vals[i + 1]]
assert locmax == [5] and locmin == [0], (locmax, locmin)
A1 = f0(5); assert A1 == 100 and f0(0) == 0
print('S1 (1) OK: x=5 극대 100, x=0 극소 0')

# (2) 역함수 존재 ⇔ 감소(증가는 불가능: x→∞에서 -∞)
assert sp.limit(fr, x, sp.oo) == -sp.oo and sp.limit(fl, x, -sp.oo) == sp.oo
cand = [R(i, 4) for i in range(-40, 61)]
ok = [k_ for k_ in cand if monotone_dec(fr.subs(a, k_), fl.subs(a, k_), k_)]
assert ok == [k_ for k_ in cand if k_ >= 5], ok[:5]
assert not any(monotone_inc(fr.subs(a, k_), fl.subs(a, k_), k_) for k_ in cand[::8])
# 감소가 아니면 일대일이 아님(증가 구간이 있음) — a<5이면 (max(a,-1),5)에서 f'>0
for k_ in [R(-3), R(0), R(49, 10)]:
    mid = (max(k_, -1) + 5) / 2
    assert dr.subs(x, mid) > 0
A2 = 5
print('S1 (2) OK: a>=5, 최솟값 5')

def nums_of(s_): return [sp.Rational(v) for v in re.findall(r'-?\d+', ''.join(re.findall(r'\\\((.*?)\\\)', s_)))]
assert nums_of(S1['ans'][0]) == [A1] and nums_of(S1['ans'][1]) == [A2]

# 정답이 본문 수와 겹치지 않음, (2) != (1)
txt = bd + ''.join(q_[0] for q_ in S1['subs'])
nums = set(re.findall(r'\d+', re.sub(r'<[^>]+>', '', txt)))
assert nums == {'0', '2', '3', '6', '15'}, nums
assert str(A1) not in nums and str(A2) not in nums and A1 != A2

# 오답 값
assert f0l.subs(x, -1) == 22                                   # x<0 식에 x=-1
assert sp.solve(dr, x) == [-1, 5]                               # 원문 습관 경계 -1
assert f0(0) == 0                                               # 꺾인 점(극소)을 극대로
for w in [r'\(0\)', r'f(-1)=22', r'\(-1\)', '최솟값 없음', '증가 조건']: assert w in S1['wrong'], w
assert 0 != A1 and 22 != A1 and -1 != A2
print('오답 OK: 0, 22, -1, 증가 조건, 최솟값 없음')

# 우회로(서답형 1): 원문 답·원문 경계(-1)로는 닿지 않음, 첫 근(-1)은 오답
assert A2 != -1 and A2 not in (0, 2, 3, 6, 15)


# 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
# 최고차항 부호를 +로: 감소가 불가능, 증가 조건으로 바뀌어 (2)의 답이 달라짐
gr = x**3 + 6 * x**2 + 15 * (x - a); gl = x**3 + 6 * x**2 - 15 * (x - a)
okp = [k_ for k_ in cand if monotone_inc(gr.subs(a, k_), gl.subs(a, k_), k_)]
assert okp and max(okp) != 5 and not any(monotone_dec(gr.subs(a, k_), gl.subs(a, k_), k_) for k_ in cand[::10])
abl('최고차항의 계수 -1', f'필요(+1이면 증가 조건, a<={max(okp)}의 최댓값 꼴로 바뀜)')
# 절댓값 계수 15를 3으로: 한쪽이 늘 음수가 아니어서 역함수 없음
hr = -x**3 + 6 * x**2 + 3 * (x - a); hl = -x**3 + 6 * x**2 - 3 * (x - a)
assert sp.discriminant(sp.diff(hl, x), x) > 0 and sp.discriminant(sp.diff(hr, x), x) > 0
assert not any(monotone_dec(hr.subs(a, k_), hl.subs(a, k_), k_) for k_ in cand[::4])
abl('절댓값 계수 15', '필요(3이면 두 조각 모두 증가 구간이 생겨 역함수가 존재하는 a가 없음)')
# (1)의 a=0 빼면 극댓값이 a에 따라 바뀜
m_a = {}
for k_ in [R(-2), R(0), R(2)]:
    def fv(xv, k_=k_): return fr.subs(a, k_).subs(x, xv) if xv >= k_ else fl.subs(a, k_).subs(x, xv)
    m_a[k_] = fv(5)
assert len(set(m_a.values())) == 3
abl('(1)의 a=0', f'필요(빼면 극댓값이 a의 식 {sp.expand(fr.subs(x, 5))})')

# 배점·형식
assert len(S1['subs']) == 2 and len(S1['ans']) == 2 and len(S1['sol']) == 2 and not S1.get('cond')
assert [q_[1] for q_ in S1['subs']] == ['5점, 풀이 과정을 쓰시오.', '5점, 풀이 과정을 쓰시오.']
pts = [[int(v_) for v_ in re.findall(r'\[(\d)점\]', line_)] for line_ in S1['rubric'][:2]]
assert [sum(p_) for p_ in pts] == [5, 5], pts
assert not re.findall(r'\[(\d)점\]', ''.join(S1['rubric'][2:]))
assert S1['level'] == '중' and S1['db_ref'] == '자체 (가장 가까운 D15)' and S1['key'] == 'D15' and S1['bunseok'] is False
for bad_w in ['이러한', '이와 같은', '오직', '값의 합']: assert bad_w not in txt, bad_w
flds = [bd] + [q_[0] for q_ in S1['subs']] + S1['rubric'] + S1['sol'] + \
       [S1['fast'], S1['wrong'], S1['note'], S1['var']] + S1['ans']
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and 'style' not in bd and '\n' not in bd
# 머리 주석에 풀이 없음
head = [l_ for l_ in open(os.path.join(HERE, 'p7.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r'100|a\s*>=|a\\ge|x=5|\(x-5\)', l_) for l_ in head), head
# 소재: 넓이·적분·접선·실근 개수·수평선 없음
for kw in ['넓이', '정적분', r'\int', '부정적분', '그림', '접선', '접하', '실근', '개수', '만나']: assert kw not in txt, kw
for bad in ['D33', 'D34', 'D37', 'D39', 'D41', 'D49', 'D50', 'D51', 'D52', 'D57', 'D58', 'D60', 'D63', 'D65', 'D67', 'D68', 'M65']:
    assert not re.search(bad + r'(?!\d)', S1['note'] + S1['precedent'] + S1['key'] + S1['var']), bad
# 앞 회차 D15 서1(13회)과 다름: 함수·방향·묻는 값
o13 = {}; exec(open(os.path.join(HERE, '..', '..', '13회', 'parts', 'p7.py')).read(), o13)
b13 = o13['SITEMS']['S1']['body'] + ''.join(q_[0] for q_ in o13['SITEMS']['S1']['subs'])
assert '최댓값' in b13 and '감소하는 구간' in b13 and '-x^3' not in b13
assert '최솟값' in txt and '극댓값' in txt and '구간' not in txt
# 인쇄 N제: 같은 함수 문항 없음, 최고차항 음수 감소형 없음
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert '-x^3+6x^2+15|x-a|' not in t_ and '15|x-a|' not in t_.replace('+15|x-a|+2', ''), fn
# 다른 parts 파일이 있으면 장치 겹침 확인
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7.py':
        o = {}; exec(open(os.path.join(HERE, fn)).read(), o)
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = it['body'] + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(v_ for _, v_ in (it.get('cond') or []))
            assert '15|x-a|' not in b_, (fn, k_)
            if '역함수' in b_: print(f'주의: {fn} {k_}번에도 역함수(장치 확인)')
            if re.search(r'\|x-[a-z0-9]\|', b_): print(f'참고: {fn} {k_}번에 절댓값 조각(장치 확인)')
print('ALL OK')
