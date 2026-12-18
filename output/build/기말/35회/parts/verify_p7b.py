# -*- coding: utf-8 -*-
# 35회 서답형2 검증 · author='claude'
# 세 답 · 실근 개수표 전수(정확 계산) · 원문 M56 직접 풀이 · 조건 빼 보기 · 오답 경로 · 오개념 경로 · 형식 · N제·다른 회차 대조
# 실행: 35회 폴더에서 python3 parts/verify_p7b.py
import sympy as sp, os, sys, re, glob
x, k = sp.symbols('x k', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']; assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S2['body']; subs = [q_ for q_, _ in S2['subs']]; txt = bd + ''.join(subs)
assert r"함수 \(f(x)=\dfrac12x^3-\dfrac92x^2+13x\)와 실수 \(k\)에 대하여 \(x\)에 대한 방정식" in bd
assert r"\[f(x)+|f(x)+x|=3x+k\]" in bd
assert r"\(k=8\)일 때, 음의 실근을 구하시오." == subs[0]
assert r"서로 다른 실근의 개수가 \(4\)가 되도록 하는 정수 \(k\)의 최솟값" in subs[1]
assert r"서로 다른 실근의 개수가 \(3\)이 되도록 하는 실수 \(k\)의 최댓값" in subs[2]
assert [p for _, p in S2['subs']] == ['3점, 답만 적으시오.', '4점, 답만 적으시오.', '3점, 답만 적으시오.']

def roots(f, inner, rhs, kv, use_abs=True):
    """f+|inner| = rhs+k 의 서로 다른 실근 집합(정확): 두 부호 갈래를 풀고 inner의 부호로 거른다"""
    out = set()
    if not use_abs:
        return set(sp.real_roots(sp.Poly(sp.expand(f + inner - rhs - kv), x)))
    for sg in (1, -1):
        p = sp.expand(f + sg * inner - rhs - kv)
        if p == 0: raise ValueError('항등식')
        for r_ in set(sp.real_roots(sp.Poly(p, x))):
            v = inner.subs(x, r_)
            s_ = sp.sign(sp.N(v, 40)) if v != 0 else 0
            if v == 0 or s_ == sg: out.add(r_)
    return out
def N(f, inner, rhs, kv, **kw): return len(roots(f, inner, rhs, kv, **kw))
def table(f, inner, rhs, crit, lo=-40, hi=40):
    """경계 후보 crit 과 그 사이·바깥 표본에서 실근 개수(조각마다 일정)를 낸다"""
    cs = sorted(set(crit)); pts = [cs[0] - 3] + [m for a_, b_ in zip(cs, cs[1:]) for m in ((a_ + b_) / 2,)] + [cs[-1] + 3]
    T = {('=', c): N(f, inner, rhs, c) for c in cs}
    T.update({('~', p): N(f, inner, rhs, p) for p in pts})
    return T

f = R(1, 2) * x**3 - R(9, 2) * x**2 + 13 * x; inner = f + x; rhs = 3 * x
# 부호: f+x = x(x^2-9x+28)/2, 이차 인수 판별식 음수
assert sp.factor(inner) == x * (x**2 - 9 * x + 28) / 2 and sp.discriminant(x**2 - 9 * x + 28, x) == -31
Hn = sp.expand(f - inner - rhs); Hp = sp.expand(f + inner - rhs)
assert Hn == -4 * x and Hp == x**3 - 9 * x**2 + 24 * x
cp = sp.solve(sp.diff(Hp, x), x); assert cp == [2, 4]
M, m = Hp.subs(x, 2), Hp.subs(x, 4); assert (M, m) == (20, 16) and Hp.subs(x, 0) == 0
# (1)
r8 = roots(f, inner, rhs, 8); neg = [v for v in r8 if v < 0]
assert neg == [-2] and len(r8) == 2
A1 = neg[0]
# (2)(3): 개수표. 경계 후보는 0(음의 근이 생기는 끝, x=0), 16, 20
T = table(f, inner, rhs, [0, 16, 20])
assert T == {('=', 0): 1, ('=', 16): 3, ('=', 20): 3, ('~', -3): 0, ('~', 8): 2, ('~', 18): 4, ('~', 23): 2}, T
cnt = {kv: N(f, inner, rhs, kv) for kv in range(-30, 61)}
four = [kv for kv, c in cnt.items() if c == 4]; assert four == [17, 18, 19]
# 조각마다 일정함을 촘촘한 유리수 표본으로 다시 확인
for n in range(-40, 261):
    kv = R(n, 8); c = N(f, inner, rhs, kv)
    exp = 0 if kv < 0 else 1 if kv == 0 else 3 if kv in (16, 20) else 4 if 16 < kv < 20 else 2
    assert c == exp, (kv, c)
A2 = min(four); three = [16, 20]; A3 = max(three)
assert (A1, A2, A3) == (-2, 17, 20)
assert roots(f, inner, rhs, 20) == {-5, 2, 5} and roots(f, inner, rhs, 16) == {-4, 1, 4}
assert r'\(-2\)' in S2['ans'][0] and r'\(17\)' in S2['ans'][1] and r'\(20\)' in S2['ans'][2]
print('S2 OK: x<0: k=-4x, x≥0: k=x^3-9x^2+24x(극대 20, 극소 16) → (1) -2, (2) 16<k<20의 17, (3) k=16, 20 중 20')

# ---- 원문 M56 직접 풀이: 21
bo, cho, anso, _ = F.I['M56']
assert anso == '21' and r'\dfrac12x^3-\dfrac92x^2+10x' in bo and r'f(x)+|f(x)+x|=6x+k' in bo
fo = R(1, 2) * x**3 - R(9, 2) * x**2 + 10 * x
co = {kv: N(fo, fo + x, 6 * x, kv) for kv in range(-40, 41)}
fo4 = [kv for kv, c in co.items() if c == 4]; assert fo4 == [1, 2, 3, 4, 5, 6] and sum(fo4) == 21
Ho = sp.expand(2 * fo + x - 6 * x); assert Ho == x**3 - 9 * x**2 + 15 * x and (Ho.subs(x, 1), Ho.subs(x, 5)) == (7, -25)
print('M56 원문 OK: 0<k<7, 합 21')
norm = lambda s: re.sub(r'\s+', '', s)
mine = norm(bd).replace('13x', '10x').replace('=3x+k', '=6x+k').replace(r'와실수\(k\)에대하여', '에대하여').replace('에대하여다음물음에답하시오.', '')
orig = norm(bo).replace(r'의서로다른실근의개수가\(4\)가되도록하는모든정수\(k\)의값의합을구하시오.', '')
assert mine == orig, (mine, orig)
print('원문 형태 OK: 발문·가운데 줄 식 틀 그대로, 10x → 13x, 6x → 3x')

# ---- 답과 본문 수
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>|\^\d|\\dfrac12|\\dfrac92', '', txt))}
print('본문 수(지수·분수 제외):', sorted(BODY), '+ 1/2, 9/2')
assert BODY == {3, 4, 8, 13}, BODY
assert not ({A1, A2, A3} & (BODY | {R(1, 2), R(9, 2)}))

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
c_ = {kv: N(f, inner, rhs, kv, use_abs=False) for kv in range(-30, 61)}
assert max(c_.values()) == 3
abl('절댓값', '필요(없으면 삼차방정식이라 실근이 4개인 k가 없음)')
g_ = R(1, 2) * x**3 - R(9, 2) * x**2 + 10 * x
c_ = [kv for kv in range(-60, 61) if N(g_, g_ + x, rhs, kv) == 4]
assert c_ and min(c_) != A2
abl("f의 일차항 '13x'", f'필요(원문의 10x로 두면 (2)가 {min(c_)}로 달라짐)')
c_ = [kv for kv in range(-60, 61) if N(f, inner, 6 * x, kv) == 4]
assert not c_ or min(c_) != A2
abl("우변 '3x'", f'필요(원문의 6x로 두면 (2)가 {min(c_) if c_ else "없음"}로 달라짐)')
assert len(r8) == 2
abl("(1) '음의'", f'필요(없으면 실근이 {len(r8)}개라 값이 하나로 정해지지 않음)')
assert all(N(f, inner, rhs, 16 + R(1, n)) == 4 for n in (2, 10, 100))
abl("(2) '정수'", '필요(없으면 16<k<20이라 최솟값이 없음)')
assert len(three) == 2
abl("(3) '최댓값'", '필요(없으면 k=16, 20 둘)')

# ---- 오답 경로
W = S2['wrong']
assert sp.solve(-x - 8, x) == [-8] and r'\(-8\)' in W
assert sp.solve(4 * x - 8, x) == [2] and r'\(2\)' in W
assert not [v for v in sp.real_roots(sp.Poly(Hp - 8, x)) if v < 0]
assert min(kv for kv in range(-30, 61) if 0 < kv < M) == 1 and r'\(1\)' in W
assert 64 - 144 + 24 < 0
assert cnt[16] == 3 and r'\(16\)' in W
assert max(four) == 19 and r'\(19\)' in W and r'\(0\)' in W
print('오답 경로 OK: (1) -8, 2 · (2) 1, 16 · (3) 16, 19, 0')

# ---- 오개념 경로가 정답으로 가지 않는지
assert not [v for v in sp.real_roots(sp.Poly(Hp - 8, x)) if v < 0]
print('오개념 ① x<0에서도 f+x≥0으로 둠: k=8에서 음의 실근 없음 → (1) 답 못 냄')
assert min(kv for kv in range(1, 61) if kv < M) != A2
print('오개념 ② 원문 범위 꼴 0<k<극댓값: (2) 1')
assert cnt[16] == cnt[20] == 3
print('오개념 ③ 접하는 k를 4개로 셈: (2) 16 · (3)에서 3개인 k를 찾지 못함')

# ---- 형식
for k_ in ('body', 'subs', 'ans', 'rubric', 'sol', 'fast', 'wrong', 'note', 'key', 'src', 'var', 'level', 'cand', 'core', 'vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops'):
    assert k_ in S2, k_
assert S2['key'] == 'M56' and S2['bunseok'] is False and S2['db_ref'] == 'M56 후보_순위 1' and S2['cand'] == 'AS2'
assert '<br>' not in txt and '<div' not in txt and '이러한' not in txt and '이와 같은' not in txt and '>' not in txt and '<' not in txt
for wd in ('넓이', '접선', '만나', '교점', '주기', '수직선', '극', '부등식', '오직', '합', '미분가능', '모든'):
    assert wd not in txt, wd
print('형식 OK')

# ---- 인쇄 N제·다른 회차 대조
nz = ''
for fn in glob.glob('/home/user/Finale/output/N제/미적분1_기말_N제_0*.md'):
    s = open(fn).read()
    for m_ in re.finditer(r'^## M56.*?(?=^## |\Z)', s, re.S | re.M): nz += m_.group(0)
assert nz
assert '13x' not in nz.replace('8x^2+13x', '') and '=3x+k' not in nz and 'x^3-9x^2+24x' not in nz
print('N제 M56 절 대조 OK: f의 일차항 13x, 우변 3x+k, x^3-9x^2+24x 없음')
hits = []
for fn in glob.glob(os.path.join(HERE, '..', '..', '*', 'parts', 'p*.py')):
    if os.path.abspath(fn).startswith(os.path.abspath(os.path.join(HERE, '..'))) or 'verify' in os.path.basename(fn): continue
    s = open(fn).read()
    if r'\dfrac92x^2+13x' in s or '|f(x)+x|=3x+k' in s: hits.append(os.path.relpath(fn, HERE))
print('다른 회차의 같은 수치 설정:', hits); assert not hits

# ---- 같은 회차 다른 parts와 겹침(있는 파일만)
for fn in sorted(glob.glob(os.path.join(HERE, 'p*.py'))):
    bn = os.path.basename(fn)
    if bn in ('p7b.py',) or bn.startswith('verify'): continue
    s = open(fn).read()
    print(f'겹침 대조 {bn}: |f(x)+ 꼴 {"있음" if "|f(x)+" in s else "없음"}, 실근 낱말 {"있음" if "실근" in s else "없음"}, 절댓값 기호 {"있음" if re.search(r"[|]", s) else "없음"}')
print('ALL OK')
