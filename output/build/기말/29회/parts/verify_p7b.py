# -*- coding: utf-8 -*-
# 29회 서답형2 후보 AS2 검증 · author='claude'
# 세 답 · 유일성(전수) · 원문 J58·뼈대 LIVE159 직접 풀이 · 조건 빼 보기 · 오답 경로 · 우회로 · 형식
# 실행: 29회 폴더에서 python3 parts/verify_p7b.py
import sympy as sp, os, sys, re
x, a = sp.symbols('x a', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']; assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S2['body']; subs = [q_ for q_, _ in S2['subs']]; txt = bd + ''.join(subs)
assert r"양수 \(a\)" in bd and r"f(x)=a(x^3-6x^2+6)" in bd and r"\mathrm{P}(6,\ f(6))" in bd
assert '선분 OP가 곡선' in bd and 'P가 아닌 점을 Q' in bd and r"\(B-A=45\)" in bd
assert r"\(a\)의 값" in subs[0] and r"점 Q의 \(x\)좌표" in subs[1] and r"\dfrac BA" in subs[2]

h = x**3 - 6 * x**2 + 6
f = a * h

# ---- 넓이를 정의대로 계산하는 일반 함수: 선분 OP(0<=x<=p) 위 교점, 위아래 부호를 직접 판정
def areas(fx, pv):
    m = fx.subs(x, pv) / pv
    g = sp.expand(fx - m * x)
    rts = sorted(set(r_ for r_ in sp.real_roots(sp.Poly(g, x)) if 0 <= r_ < pv))
    assert g.subs(x, pv) == 0
    if len(rts) != 1: return None                      # 선분 위 P가 아닌 교점이 하나가 아님
    q = rts[0]
    A_ = sp.integrate(g, (x, 0, q)); B_ = sp.integrate(-g, (x, q, pv))
    # 둘러싸인 부분: 한 구간 안에서 부호가 일정해야 함
    s1 = g.subs(x, q / 2); s2 = g.subs(x, (q + pv) / 2)
    return q, sp.Abs(A_), sp.Abs(B_), sp.sign(s1), sp.sign(s2)

# ---- (1) a>0 일반: B-A=90a
g = sp.expand(f - (f.subs(x, 6) / 6) * x)
assert f.subs(x, 6) == 6 * a and sp.factor(g) == a * (x - 6) * (x - 1) * (x + 1)
assert sp.integrate(a * x - f, (x, 0, 6)) == 90 * a
assert sp.Rational(1, 2) * 6 * (6 * a) - sp.integrate(f, (x, 0, 6)) == 90 * a      # 삼각형 - 곡선 아래
assert sp.integrate(h, (x, 0, 6)) == -72
# 정의대로(양수 a 격자 전수): B-A=45 인 a
cand_a = [R(i, 24) for i in range(1, 121)]
hit = []
for av in cand_a:
    q, A_, B_, s1, s2 = areas(f.subs(a, av), 6)
    assert q == 1 and s1 == 1 and s2 == -1           # 0<x<1 곡선이 위, 1<x<6 선분이 위
    if B_ - A_ == 45: hit.append(av)
assert hit == [R(1, 2)], hit
A1 = hit[0]
assert sp.solve(sp.Eq(90 * a, 45), a) == [R(1, 2)]
print('S2 (1) OK: B-A=90a, a=1/2 유일(양수 격자 전수)')

# ---- (2) Q의 x좌표: a와 무관
for av in (R(1, 3), R(1, 2), 1, 2):
    assert areas(f.subs(a, av), 6)[0] == 1
assert sorted(sp.solve(sp.expand(h - x), x)) == [-1, 1, 6]
A2 = sp.Integer(1)
print('S2 (2) OK: 교점 x=-1, 1, 6 가운데 선분 위 P가 아닌 점 x=1 (a와 무관)')

# ---- (3) B/A: a와 무관
q, A_, B_, _, _ = areas(f.subs(a, A1), 6)
assert A_ == R(15, 8) and B_ == R(375, 8) and B_ - A_ == 45
A3 = B_ / A_; assert A3 == 25
for av in (R(1, 3), 1, 2):
    _, Aa, Ba, _, _ = areas(f.subs(a, av), 6); assert Ba / Aa == 25 and Aa == R(15, 4) * av and Ba == R(375, 4) * av
print('S2 (3) OK: A=15a/4, B=375a/4, B/A=25 ((1)의 a와 무관: a=1/3, 1, 2로 확인)')

def val(s_):
    m = re.search(r'\\\((.*?)\\\)', s_).group(1)
    mm = re.fullmatch(r'(-?)\\dfrac(\d)(\d)', m)
    return (R(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)) if mm else sp.Integer(m)
got = [val(s_) for s_ in S2['ans']]
assert got == [A1, A2, A3] == [R(1, 2), 1, 25], got

# ---- 원문 J58 직접 풀이: 45/4 (⑤)
bo, cho, anso, _ = F.I['J58']
assert anso == '⑤' and cho[4] == r'\dfrac{45}4' and "f(1)=f(2)=0" in bo
c = sp.Symbol('c'); fo = (x - 1) * (x - 2) * (x - c)
cv = sp.solve(sp.Eq(sp.diff(fo, x).subs(x, 0), -7), c); assert cv == [-3]
fo = sp.expand(fo.subs(c, -3)); assert fo == x**3 - 7 * x + 6
qo, Ao, Bo, s1o, s2o = areas(fo, 3)
assert sp.simplify(Bo - Ao - R(45, 4)) == 0 and s1o == 1 and s2o == -1
print('J58 원문 OK: B-A=45/4 (⑤)')
# 뼈대 LIVE2-04-159: a(x+1)(x-2)^2, P의 x좌표 4, B-A=4 → a=1/6
fl = (x + 1) * (x - 2)**2
assert sp.integrate(fl.subs(x, 4) / 4 * x - fl, (x, 0, 4)) == 24 and sp.solve(sp.Eq(24 * a, 4), a) == [R(1, 6)]
print('LIVE159 뼈대 OK: 차 24a=4, a=1/6 (이 문항은 함수·P·조건 수치·묻는 값이 다름)')

# ---- 답이 서로 다르고 본문 수·서답형1 답과 다름
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>', '', txt))}
print('본문 수:', sorted(BODY))
assert BODY == {2, 3, 6, 45}, BODY
assert len(set(got)) == 3 and not ({abs(v) for v in got} & BODY)
p7 = os.path.join(ROOT, 'parts', 'p7.py')
if os.path.exists(p7):
    _p = {}; exec(open(p7).read(), _p)
    s1 = {sp.Integer(mm) for a_ in _p['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((-?\d+)\\\)', a_)}
    assert not (s1 & set(got)), s1
    print('서답형1 답과 겹치지 않음', sorted(s1))

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
# '양수' 빼기: a<0 도 정의대로 계산하면 B-A=45 만족
neg = []
for av in [-R(i, 24) for i in range(1, 121)]:
    r_ = areas(f.subs(a, av), 6)
    if r_ and r_[2] - r_[1] == 45: neg.append(av)
assert neg == [-R(1, 2)], neg
abl("'양수 a'", '필요(빼면 a=-1/2도 B-A=45를 만족해 (1)이 두 값)')
# 'B-A=45' 빼기
assert len({areas(f.subs(a, av), 6)[2] - areas(f.subs(a, av), 6)[1] for av in (R(1, 2), 1, 2)}) == 3
abl('B-A=45', '필요(빼면 a 미정 — (2)·(3)은 그대로)')
# '선분 OP' → 직선 OP 이면 x=-1 도 교점
assert sorted(sp.solve(sp.expand(h - x), x))[0] == -1
abl("'선분 OP'·'P가 아닌 점'", '필요(직선이면 x=-1도 교점이라 Q가 둘, P를 빼지 않으면 x=6도)')
# P의 x좌표 6 을 바꾸면 (1)이 달라짐
alt = sp.integrate((f.subs(x, 4) / 4) * x - f, (x, 0, 4))
assert sp.solve(sp.Eq(alt, 45), a) != [R(1, 2)]
abl('P(6, f(6))', '필요(x좌표를 4로 바꾸면 차가 달라져 a가 바뀜)')
# 상수항 6 을 바꾸면 Q, 비가 달라짐
r2 = areas((x**3 - 6 * x**2 + 12), 6)
assert r2 is None or r2[0] != 1
abl('상수항 6', '필요(바꾸면 Q의 x좌표·비가 달라짐)')

# ---- 오답 경로 값
W = S2['wrong']
assert sp.solve(sp.Eq(72 * a, 45), a) == [R(5, 8)]
assert sp.solve(sp.Eq(18 * a, 45), a) == [R(5, 2)]
assert sp.solve(sp.Eq(R(375, 4) * a, 45), a) == [R(12, 25)]
assert sp.solve(sp.Eq(-90 * a, 45), a) == [-R(1, 2)]
assert 45 / R(15, 8) == 24 and (45 - R(15, 8)) / R(15, 8) == 23
assert (a * x).subs({a: R(1, 2), x: 1}) == R(1, 2)
for w in [r'\(\dfrac58\)', r'\(\dfrac52\)', r'\(\dfrac{12}{25}\)', r'\(-\dfrac12\)', r'\(-1\)', r'=24\)', r'\(23\)', r'\(\dfrac1{25}\)']:
    assert w in W, w
wrong1 = {R(5, 8), R(5, 2), R(12, 25), -R(1, 2)}
assert A1 not in wrong1
print('오답 OK: (1) 5/8, 5/2, 12/25, -1/2 · (2) -1, 1/2 · (3) 24, 23, 1/25')

# ---- 우회로
# ① 정수 짐작: (1)의 답은 정수가 아님. 양의 정수 a 로는 B-A=45 불가
assert all(90 * n != 45 for n in range(1, 10))
# ② Q를 짐작해도 a는 정해지지 않음(Q는 a와 무관) → 넓이 조건 필수
# ③ 구간 끝·본문 수 일치 없음
assert not ({A1, A2, A3} & {R(v) for v in BODY})
# ④ 첫 갈래(원문 습관: 한 적분)로 가면 정답 — 원리 유지형(학교식)이라 그대로, 삼각형을 빼먹은 습관은 5/8
# ⑤ (3) 을 B=A+45 수치로 가면 (1)의 a 필요, 비로 가면 불필요
print('우회로 OK: 정수 짐작 불가, 넓이 조건 없이는 a 미정, 본문 수와 불일치')

# ---- 형식·배점
assert len(S2['subs']) == 3 and len(S2['ans']) == 3 and len(S2['sol']) == 3 and not S2.get('cond')
assert [q_[1] for q_ in S2['subs']] == ['4점, 답만 적으시오.', '3점, 답만 적으시오.', '3점, 답만 적으시오.']
pts = [int(v_) for line_ in S2['rubric'] for v_ in re.findall(r'\[(\d)점\]', line_)]
assert pts == [4, 3, 3], pts
assert S2['level'] == '중상' and S2['db_ref'] == 'J58 후보_순위 2' and S2['key'] == 'J58' and S2['bunseok'] is False and S2['cand'] == 'AS2'
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '그림', '|', '절댓값', '실근', '접선', '개수', '<img']:
    assert bad_w not in txt, bad_w
flds = [bd] + subs + S2['rubric'] + S2['sol'] + [S2['fast'], S2['wrong'], S2['note'], S2['var']] + S2['ans'] + list(S2['core'].values())
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m and '>' not in m, m
    for m in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m and '>' not in m, m
assert '<div' not in bd and 'style=' not in bd and '\n' not in bd
head = [l_ for l_ in open(os.path.join(HERE, 'p7b.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r"=\s*-?[0-9]|dfrac|한 적분|약분", l_) for l_ in head), head
# 문장 길이: 원문 이상(원문의 90% 하한)
ln = lambda s_: len(re.sub(r'<[^>]+>|\s', '', s_))
assert ln(txt) >= 0.9 * ln(F.I['J58'][0]), (ln(txt), ln(F.I['J58'][0]))
# 인쇄 N제·이전 회차와 같은 함수 없음
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert 'a(x^3-6x^2+6)' not in t_, fn
B0 = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B0)):
    pd = os.path.join(B0, r_, 'parts')
    if r_ == '29회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if fn.endswith('.py') and not fn.startswith('verify'):
            assert 'a(x^3-6x^2+6)' not in open(os.path.join(pd, fn)).read(), (r_, fn)
# ---- 같은 회차 다른 parts와 소재·장치 대조(본문 글자)
cnt = {'넓이': [], '적분': [], '선분': []}
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7b.py':
        o = {}
        try: exec(open(os.path.join(HERE, fn)).read(), o)
        except Exception as e_: print(f'참고: {fn} 읽기 실패({type(e_).__name__})'); continue
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = str(it.get('body', '')) + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(str(v_) for _, v_ in (it.get('cond') or [])) + str(it.get('after') or '')
            assert 'a(x^3-6x^2+6)' not in b_, (fn, k_)
            if it.get('key') == 'J58': print(f'참고: {fn} {k_}번도 J58')
            for w_ in cnt:
                if w_ in b_ or (w_ == '적분' and r'\int' in b_): cnt[w_].append(str(k_))
            assert not ('선분 OP' in b_ and '넓이' in b_), (fn, k_)       # 같은 장치(원점 할선과 넓이의 차)
print('회차 안 소재(이 문항 제외, 지금 있는 parts):', {k_: v_ for k_, v_ in cnt.items()})
print('ALL OK')
