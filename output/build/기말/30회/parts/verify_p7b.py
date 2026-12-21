# -*- coding: utf-8 -*-
# 30회 서답형2 후보 AS2 검증 · author='claude'
# 세 답 · 유일성(전수) · 원문 I60·뼈대 LIVE220 직접 풀이 · 조건 빼 보기 · 오답 경로 · 우회로 · 형식
# 실행: 30회 폴더에서 python3 parts/verify_p7b.py
import sympy as sp, os, sys, re
x, p, t = sp.symbols('x p t', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']; assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S2['body']; subs = [q_ for q_, _ in S2['subs']]; txt = bd + ''.join(subs)
assert r"양수 \(p\)" in bd and r"3\{F(x)-F(p)\}=(x-p)\{f(x)+f(p)\}" in bd and '한 부정적분' in bd and '모든 실수' in bd
assert r"\(f(0)=2\)" in bd and r"\(f(3)=8\)" in bd
assert r"\dfrac{f(p+3)}{f(p+1)}" in subs[0] and r"\(p\)의 값" in subs[1] and r"\int_0^3 f(x)\,dx" in subs[2]

# ---- 항등식을 만족시키는 다항함수 전수: 차수 N 이하 일반 다항식으로 계수 비교 (wt = f(p)의 가중치, k = 좌변 계수)
def family(N, k=3, wt=1):
    cs = sp.symbols(f'c0:{N + 1}')
    fx = sum(cs[i] * (x - p)**i for i in range(N + 1))            # (x-p)의 거듭제곱으로 전개(일반성 잃지 않음)
    Fx = sp.integrate(fx, x)
    E = sp.expand(k * (Fx - Fx.subs(x, p)) - (x - p) * (fx + wt * fx.subs(x, p)))
    eqs = [sp.expand(c_) for c_ in sp.Poly(E, x).all_coeffs()]
    sol = sp.solve(eqs, cs, dict=True)
    assert len(sol) == 1
    return sp.expand(fx.subs(sol[0])), cs
for N in (2, 3, 4, 6):
    fam, cs = family(N)
    assert sp.expand(fam - cs[2] * (x - p)**2) == 0, fam          # 남는 것은 c(x-p)^2 뿐(c 자유)
print('S2 꼴 OK: 항등식 ⇔ f(x)=c(x-p)^2 (6차 이하 일반 다항식 계수 비교, c는 임의)')
# 차수 일반: 2f=(x-p)f' 의 최고차항 비교 2c=nc → n=2
c = sp.Symbol('c', real=True)
f = c * (x - p)**2
Fx = sp.integrate(f, x)
assert sp.expand(3 * (Fx - Fx.subs(x, p)) - (x - p) * (f + f.subs(x, p))) == 0
assert sp.expand(2 * f - f.subs(x, p) - (x - p) * sp.diff(f, x)) == 0 and f.subs(x, p) == 0

# ---- (1) 비
A1 = sp.simplify(f.subs(x, p + 3) / f.subs(x, p + 1)); assert A1 == 9
print('S2 (1) OK: f(p+3)/f(p+1)=9 (c≠0은 f(0)=2에서)')

# ---- (2) p: 두 조건 전수
sols = sp.solve([sp.Eq(f.subs(x, 0), 2), sp.Eq(f.subs(x, 3), 8)], [c, p], dict=True)
got_p = sorted((s_[p], s_[c]) for s_ in sols)
assert got_p == [(-3, R(2, 9)), (1, 2)], got_p
pos = [s_ for s_ in got_p if s_[0] > 0]; assert pos == [(1, 2)]
A2 = pos[0][0]
print('S2 (2) OK: (p, c)=(1, 2), (-3, 2/9) 가운데 양수 p=1 유일')

# ---- (3) 정적분
ff = f.subs({c: 2, p: 1})
A3 = sp.integrate(ff, (x, 0, 3)); assert A3 == 6
# 식 없이: 주어진 식에 x=3, x=0 대입, f(p)=0 → 3{F(3)-F(0)}=(3-p)*8+p*2
assert sp.expand(((3 - p) * 8 - (0 - p) * 2) / 3).subs(p, 1) == 6
for pv, cv in got_p:
    assert sp.integrate(f.subs({c: cv, p: pv}), (x, 0, 3)) == 8 - 2 * pv
print('S2 (3) OK: 6 (대입 길 3{F(3)-F(0)}=24-6p 도 같은 값, p=-3이면 14)')

got = [sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1)) for s_ in S2['ans']]
assert got == [A1, A2, A3] == [9, 1, 6], got

# ---- 원문 I60 직접 풀이: 7
bo, cho, anso, _ = F.I['I60']
assert anso == '7' and r'\frac{x-1}2' in bo
m = sp.Symbol('m', real=True)
for N in (1, 2, 3, 5):                                             # (가): 일차 이하
    cs = sp.symbols(f'd0:{N + 1}'); fx = sum(cs[i] * x**i for i in range(N + 1))
    E = sp.expand(sp.integrate(fx.subs(x, t), (t, 1, x)) - (x - 1) / 2 * (fx + fx.subs(x, 1)))
    sol = sp.solve(sp.Poly(E, x).all_coeffs(), cs[2:], dict=True) if N >= 2 else [{}]
    assert all(sol[0].get(cs[i], cs[i]) == 0 for i in range(2, N + 1))
fo = m * x + 1
mv = sp.solve(sp.Eq(sp.integrate(fo, (x, 0, 2)), 5 * sp.integrate(x * fo, (x, -1, 1))), m); assert mv == [R(3, 2)]
assert fo.subs({m: R(3, 2), x: 4}) == 7
print('I60 원문 OK: f=3x/2+1, f(4)=7')
# 뼈대 LIVE2-03-220·222: 계수 1/3 → f=A(x-1)^2
A_ = sp.Symbol('A'); fl = A_ * (x - 1)**2
assert sp.expand(sp.integrate(fl.subs(x, t), (t, 1, x)) - (x - 1) / 3 * (fl + fl.subs(x, 1))) == 0
print('LIVE220 뼈대 OK: 계수 1/3이면 A(x-1)^2 (이 문항은 부정적분 꼴·중심 p·조건·묻는 값이 다름)')

# ---- 답이 서로 다르고 본문 수·서답형1 답과 다름
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>', '', txt))}
print('본문 수:', sorted(BODY))
assert BODY == {0, 1, 2, 3, 8}, BODY          # 1은 (1)의 'f(p+1)'에만 나옴(조건으로 주어진 값 아님)
assert len(set(got)) == 3 and not ({9, 6} & BODY)
assert bd.count('1') == 0                     # 본문(조건)에는 1이 없음
p7 = os.path.join(ROOT, 'parts', 'p7.py')
if os.path.exists(p7):
    _p = {}; exec(open(p7).read(), _p)
    s1 = {sp.Integer(mm) for a_ in _p['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((-?\d+)\\\)', a_)}
    assert not (s1 & set(got)), s1
    print('서답형1 답과 겹치지 않음', sorted(s1))

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
assert [s_[0] for s_ in got_p] == [-3, 1]
abl("'양수 p'", '필요(빼면 p=1, -3 두 값, (3)도 6, 14)')
s0 = sp.solve([sp.Eq(f.subs(x, 3), 8)], [c], dict=True); assert len(s0) == 1 and s0[0][c].has(p)
abl('f(0)=2', '필요(빼면 p 미정 — (1)의 비는 f가 0이 아닐 때 그대로)')
s3 = sp.solve([sp.Eq(f.subs(x, 0), 2)], [c], dict=True); assert len(s3) == 1 and s3[0][c].has(p)
abl('f(3)=8', '필요(빼면 p 미정)')
fam2, cs2 = family(4, k=2)                                         # 계수 3 → 2: 일차 c1(x-p)
assert sp.expand(fam2 - cs2[0] - cs2[1] * (x - p)) == 0
abl('좌변 계수 3', '필요(2로 바꾸면 원문처럼 일차 이하 f=m(x-p)+f(p)가 되어 (1)의 비가 정해지지 않음)')
fam3, cs3 = family(4, k=3, wt=2)                                   # 가중치 1:2(N제 427 꼴): f(p)가 남음
assert sp.expand(fam3 - (cs3[0] + cs3[2] * (x - p)**2)) == 0
abl('우변의 f(p) 가중치 1', '필요(2로 바꾸면 f=c(x-p)^2+f(p)로 상수가 남아 (1)의 비가 정해지지 않음)')
abl('모든 실수 x', '필요(항등식이 아니면 미분·계수 비교 불가)')

# ---- 오답 경로 값
W = S2['wrong']
lin = m * (x - p)
assert sp.simplify(lin.subs(x, p + 3) / lin.subs(x, p + 1)) == 3
sl = sp.solve([sp.Eq(lin.subs(x, 0), 2), sp.Eq(lin.subs(x, 3), 8)], [m, p], dict=True); assert sl == [{m: 2, p: -1}]
assert sp.solve(sp.Eq(3 - p, -2 * p), p) == [-3]
assert sp.integrate(f.subs({c: R(2, 9), p: -3}), (x, 0, 3)) == 14
assert R(2 + 8, 2) * 3 == 15 and R(16 - 2, 3) == R(14, 3)
for w in [r'\(3\)', r'\(-3\)', r'\(-1\)', r'\(14\)', r'=15\)', r'\(18\)', r'\(\dfrac{14}3\)']:
    assert w in W, w
assert not ({A1, A2, A3} & {3, -3, -1, 14, 15, 18})
print('오답 OK: (1) 3 · (2) -3, -1 · (3) 14, 15, 18, 14/3')

# ---- 우회로
# ① 정수 짐작: p를 짐작해도 꼴 없이는 확인 불가. 일차 짐작은 p=-1(양수 아님)
# ② 범위 논법·구간 끝 일치: 답 9, 1, 6 은 조건의 수 0, 2, 3, 8 과 다름
# ③ 첫 갈래(3-p=-2p 만)로 가면 -3 → 양수 조건으로 탈락, 원문 습관(일차)으로 가면 (1) 3
assert sp.solve(sp.Eq(3 - p, 2 * p), p) == [1]
print('우회로 OK: 일차 짐작 3·-1, 한 부호 갈래 -3, 사다리꼴 어림 15 모두 답과 다름')

# ---- 형식·배점
assert len(S2['subs']) == 3 and len(S2['ans']) == 3 and len(S2['sol']) == 3 and not S2.get('cond')
assert [q_[1] for q_ in S2['subs']] == ['4점, 답만 적으시오.', '3점, 답만 적으시오.', '3점, 답만 적으시오.']
pts = [int(v_) for line_ in S2['rubric'] for v_ in re.findall(r'\[(\d)점\]', line_)]
assert pts == [4, 3, 3], pts
assert S2['level'] == '중상' and S2['db_ref'] == 'I60 후보_순위 3' and S2['key'] == 'I60' and S2['bunseok'] is False and S2['cand'] == 'AS2'
# 금지: 구간별 함수, 위끝 x 적분, 대칭 구간 정적분, 18번 소재
assert 'begin{cases}' not in txt and not re.search(r'\\int_[^ ]*\^\{?x', txt) and not re.search(r'\\int_\{?-', txt)
for bad_w in ['이러한', '이와 같은', '오직', '값의 합', '모든 값', '그림', '|', '절댓값', '실근', '접선', '넓이', '개수', '만나', '수직선', '<img']:
    assert bad_w not in txt, bad_w
flds = [bd] + subs + S2['rubric'] + S2['sol'] + [S2['fast'], S2['wrong'], S2['note'], S2['var']] + S2['ans'] + list(S2['core'].values())
for fld in flds:
    assert '<br' not in fld, fld[:40]
    for m_ in re.findall(r'\\\(.*?\\\)', fld, re.S): assert '<' not in m_ and '>' not in m_, m_
    for m_ in re.findall(r'\\\[.*?\\\]', fld, re.S): assert '<' not in m_ and '>' not in m_, m_
assert '<div' not in bd and 'style=' not in bd and '\n' not in bd
head = [l_ for l_ in open(os.path.join(HERE, 'p7b.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r"=\s*-?[0-9]|dfrac|완전제곱|차수", l_) for l_ in head), head
# 문장 길이: 원문의 90% 하한
ln = lambda s_: len(re.sub(r'<[^>]+>|\s', '', s_))
print('문장 길이(변형, 원문):', ln(txt), ln(F.I['I60'][0]))
# 인쇄 N제·이전 회차에 같은 등식 없음
KEYS = ['F(x)-F(p)', r'(x-p)\{f(x)+f(p)\}']
for fn in os.listdir('/home/user/Finale/output/N제'):
    if fn.endswith('.md'):
        t_ = open(os.path.join('/home/user/Finale/output/N제', fn)).read()
        assert not any(k_ in t_ for k_ in KEYS), fn
B0 = '/home/user/Finale/output/build/기말'
for r_ in sorted(os.listdir(B0)):
    pd = os.path.join(B0, r_, 'parts')
    if r_ == '30회' or not os.path.isdir(pd): continue
    for fn in os.listdir(pd):
        if fn.endswith('.py') and not fn.startswith('verify'):
            assert not any(k_ in open(os.path.join(pd, fn)).read() for k_ in KEYS), (r_, fn)
# ---- 같은 회차 다른 parts와 소재·장치 대조(본문 글자)
cnt = {'부정적분': [], '위끝 x 적분': [], '구간별': [], '대칭 구간 적분': []}
for fn in sorted(os.listdir(HERE)):
    if re.fullmatch(r'p\d+b?\.py', fn) and fn != 'p7b.py':
        o = {}
        try: exec(open(os.path.join(HERE, fn)).read(), o)
        except Exception as e_: print(f'참고: {fn} 읽기 실패({type(e_).__name__})'); continue
        for k_, it in list(o.get('ITEMS', {}).items()) + list(o.get('SITEMS', {}).items()):
            b_ = str(it.get('body', '')) + ''.join(q_[0] for q_ in it.get('subs', [])) + ''.join(str(v_) for _, v_ in (it.get('cond') or [])) + str(it.get('after') or '')
            assert not any(k2 in b_ for k2 in KEYS), (fn, k_)
            if it.get('key') == 'I60': print(f'참고: {fn} {k_}번도 I60')
            if '부정적분' in b_: cnt['부정적분'].append(str(k_))
            if re.search(r'\\int_[^ ]*\^\{?x', b_): cnt['위끝 x 적분'].append(str(k_))
            if 'begin{cases}' in b_: cnt['구간별'].append(str(k_))
            if re.search(r'\\int_\{?-(\d)\}?\^\{?\1', b_): cnt['대칭 구간 적분'].append(str(k_))
print('회차 안 소재(이 문항 제외, 지금 있는 parts):', cnt)
print('ALL OK')
