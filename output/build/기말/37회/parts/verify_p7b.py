# -*- coding: utf-8 -*-
# 37회 서답형2 검증 · author='claude'
# 세 답 · 후보 전수(정확 계산) · 원문 D45 직접 풀이 · 원문 형태 · 조건 빼 보기 · 오답·오개념 경로 · 형식 · N제·다른 회차 대조
# 실행: 37회 폴더에서 python3 parts/verify_p7b.py
import sympy as sp, os, sys, re, glob
x, r, a, b, c = sp.symbols('x r a b c', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']; assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S2['body']; cd = dict(S2['cond']); subs = [q_ for q_, _ in S2['subs']]
txt = bd + ''.join(cd.values()) + S2['after'] + ''.join(subs)
assert bd == r"최고차항의 계수가 \(1\)인 삼차함수 \(f(x)\)가 다음 조건을 만족시킨다."
assert cd['가'] == r"양수 \(k\)에 대하여 \(\displaystyle\lim_{x\to2}\frac{\{f(x)\}^2-9}{(x-2)^2}=k\)이다."
assert cd['나'] == r"함수 \(f(x)\)가 열린구간 \((3,\ 5)\)에 속하는 모든 \(x\)에서 \(f(x)\ge f(4)\)이다."
assert subs == [r"\(f'(6)\)의 값을 구하시오.", r"\(k\)의 값을 구하시오.", r"닫힌구간 \([0,\ 6]\)에서 함수 \(f(x)\)의 최솟값을 구하시오."]
assert [p for _, p in S2['subs']] == ['3점, 답만 적으시오.', '4점, 답만 적으시오.', '3점, 답만 적으시오.']

def minimal_on(f, q, lo, hi):
    """열린구간 (lo,hi)의 모든 x에서 f(x)>=f(q) 인지(정확): 구간 안 임계점과 끝점 극한 비교"""
    d = sp.diff(f, x); pts = [t for t in sp.real_roots(sp.Poly(d, x)) if lo < t < hi]
    vals = [f.subs(x, t) for t in pts] + [f.subs(x, lo), f.subs(x, hi)]
    return all(sp.simplify(v - f.subs(x, q)) >= 0 for v in vals)
def cmin(f, lo, hi):
    """닫힌구간 [lo,hi]에서 f의 최솟값(정확): 구간 안 임계점과 양 끝"""
    pts = [t for t in sp.real_roots(sp.Poly(sp.diff(f, x), x)) if lo < t < hi] + [lo, hi]
    return min(f.subs(x, t) for t in pts)
def families(p, num, lead=1):
    """(가)의 극한이 존재하는 lead·x^3+ax^2+bx+c 전부: num(f)가 (x-p)^2 으로 나누어떨어짐(일반 계수에서 직접, a를 매개변수로)"""
    f = lead * x**3 + a * x**2 + b * x + c
    _, rem = sp.div(sp.Poly(sp.expand(num(f)), x), sp.Poly((x - p)**2, x))
    return [sp.expand(f.subs(s_)) for s_ in sp.solve(rem.all_coeffs(), [b, c], dict=True)]
def solve_all(p, num, q, lo, hi, lead=1):
    """(가) 극한 존재 + (나) 를 만족시키는 f 전부와 그 극한값 k (k의 부호 조건 적용 전)"""
    out = []
    for fg in families(p, num, lead):
        for av in sp.solve(sp.diff(fg, x).subs(x, q), a):       # 열린구간 안에서 최소 ⇒ f'(q)=0 (필요조건)
            fv = sp.expand(fg.subs(a, av))
            if minimal_on(fv, q, lo, hi): out.append((fv, sp.limit(num(fv) / (x - p)**2, x, p)))
    return out

NUM = lambda f: f**2 - 9
fams = families(2, NUM)
assert len(fams) == 2 and sorted(g_.subs(x, 2) for g_ in fams) == [-3, 3] and all(sp.diff(g_, x).subs(x, 2) == 0 for g_ in fams)
for fg in fams:                                                  # f'(4)=0 은 a의 일차방정식, 그 밖의 a에서는 (나)가 깨짐(표본)
    assert sp.Poly(sp.diff(fg, x).subs(x, 4), a).degree() == 1
    for n in range(-120, 41):
        fv = fg.subs(a, R(n, 4))
        if sp.diff(fv, x).subs(x, 4) == 0: continue
        assert not minimal_on(fv, 4, 3, 5), n
cands = solve_all(2, NUM, 4, 3, 5)
tab = sorted((g_.subs(x, 2), k_) for g_, k_ in cands)
print('조건별 후보표 (가)의 극한 존재+(나): (f(2), k) =', tab)
assert tab == [(-3, 18), (3, -18)]
ok = [(g_, k_) for g_, k_ in cands if k_ > 0]; assert len(ok) == 1
f, k = ok[0]
assert sp.expand(f - ((x - 2)**2 * (x - 5) - 3)) == 0 and f == x**3 - 9 * x**2 + 24 * x - 23
assert sp.expand(sp.diff(f, x) - 3 * (x - 2) * (x - 4)) == 0
assert all(sp.expand(sp.diff(g_, x) - sp.diff(f, x)) == 0 for g_, _ in cands)      # (1)은 두 후보에 공통
LO, HI = 0, 6
A1 = sp.diff(f, x).subs(x, 6); A2 = k; A3 = cmin(f, LO, HI)
assert (f.subs(x, 0), f.subs(x, 2), f.subs(x, 4), f.subs(x, 6)) == (-23, -3, -7, 13)
assert (A1, A2, A3) == (24, 18, -23) and A3 == f.subs(x, LO) < f.subs(x, 4)        # 왼쪽 끝 값이 극솟값보다 작음: 견주어야 정해짐
assert sp.solve(sp.Eq(f, f.subs(x, 4)), x) == [1, 4]                               # f(x)=f(4)인 x는 1, 4뿐: 왼쪽 끝 0은 두 값이 같아지는 점이 아님
assert r'\(24\)' in S2['ans'][0] and r'\(18\)' in S2['ans'][1] and r'\(-23\)' in S2['ans'][2]
print("S2 OK: 후보 둘 가운데 k>0 인 f=(x-2)^2(x-5)-3 하나, f'=3(x-2)(x-4), (1) f'(6)=24, (2) k=18, (3) [0,6]에서 최솟값 f(0)=-23 (극솟값 f(4)=-7)")
assert sp.expand(x**3 - 9 * x**2 + 24 * x - 20 - (x - 2)**2 * (x - 5)) == 0

# ---- 원문 D45 직접 풀이: 102
bo, cho, anso, _ = F.I['D45']
assert anso == '102' and cho is None and r'x\to-2' in bo and r'(3,\ 5)' in bo
so = solve_all(-2, lambda f: f - 2, 4, 3, 5)
assert len(so) == 1 and sp.expand(so[0][0] - ((x + 2)**2 * (x - 7) + 2)) == 0 and so[0][0].subs(x, 8) == 102 and so[0][1] == -9
print('D45 원문 OK: f-2=(x+2)^2(x-7), k=-9, f(8)=102')
norm = lambda s: re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', s))
mine = norm(bd + '(가)' + cd['가'] + '(나)' + cd['나'])
mine = mine.replace('양수', '실수').replace(r'x\to2}', r'x\to-2}').replace(r'\{f(x)\}^2-9', 'f(x)-2').replace('(x-2)^2', '(x+2)^2')
orig = norm(bo).replace(r'만족시킬때,\(f(8)\)의값을구하시오.', '만족시킨다.')
assert mine == orig, (mine, orig)
print('원문 형태 OK: 발문·(가)·(나) 꼴 그대로, 실수 k → 양수 k, x→-2 → 2, 분자 f(x)-2 → {f(x)}^2-9, (나)는 원문 그대로')

# ---- 답과 본문 수
BODY = {abs(sp.Integer(v)) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|<[^>]+>|\^\d', '', txt))}
print('본문 수(절댓값):', sorted(BODY))
assert BODY == {0, 1, 2, 3, 4, 5, 6, 9}, BODY
assert not ({abs(A1), abs(A2), abs(A3)} & BODY)

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S2 {cn}: {m_}')
c2 = [(g_, k_) for g_, k_ in solve_all(2, NUM, 4, 3, 5, lead=2) if k_ > 0]
assert len(c2) == 1 and (sp.diff(c2[0][0], x).subs(x, 6), c2[0][1], cmin(c2[0][0], LO, HI)) != (A1, A2, A3)
abl("'최고차항의 계수가 1'", f"필요(계수 2이면 f'(6)={sp.diff(c2[0][0], x).subs(x, 6)}, k={c2[0][1]}, 최솟값={cmin(c2[0][0], LO, HI)})")
assert len(cands) == 2 and len({k_ for _, k_ in cands}) == 2 and len({cmin(g_, LO, HI) for g_, _ in cands}) == 2
abl("(가)의 '양수'", f'필요(실수로 두면 f가 둘: k={sorted(k_ for _, k_ in cands)}, 최솟값={sorted(cmin(g_, LO, HI) for g_, _ in cands)}. (1)은 그대로)')
c4 = [(g_, k_) for g_, k_ in solve_all(2, lambda f: f**2 - 4, 4, 3, 5) if k_ > 0]
assert len(c4) == 1 and (c4[0][1], cmin(c4[0][0], LO, HI)) != (A2, A3)
abl("(가)의 분자의 '9'", f'필요(4로 두면 k={c4[0][1]}, 최솟값={cmin(c4[0][0], LO, HI)})')
c1 = [(g_, k_) for g_, k_ in solve_all(1, NUM, 4, 3, 5) if k_ > 0]
assert not c1 or (sp.diff(c1[0][0], x).subs(x, 6), c1[0][1]) != (A1, A2)
abl("극한의 점 '2'", '필요(1로 두면 ' + (f"f'(6)={sp.diff(c1[0][0], x).subs(x, 6)}, k={c1[0][1]}" if c1 else '조건을 만족시키는 f가 없음') + ')')
g1, g2 = [fg for fg in fams if fg.subs(x, 2) == -3][0].subs(a, -9), [fg for fg in fams if fg.subs(x, 2) == -3][0].subs(a, -12)
assert all(sp.limit(NUM(g_) / (x - 2)**2, x, 2) > 0 for g_ in (g1, g2)) and sp.diff(g1, x).subs(x, 6) != sp.diff(g2, x).subs(x, 6)
abl('(나)', '필요(없으면 매개변수가 남아 (1)·(2)·(3)이 정해지지 않음)')
c3 = [(g_, k_) for g_, k_ in solve_all(2, NUM, 3, 2, 4) if k_ > 0]
assert not c3 or (sp.diff(c3[0][0], x).subs(x, 6), c3[0][1]) != (A1, A2)
abl("(나)의 '(3, 5)'·'f(4)'", '필요((2,4)·f(3)으로 두면 ' + (f"f'(6)={sp.diff(c3[0][0], x).subs(x, 6)}, k={c3[0][1]}" if c3 else '조건을 만족시키는 f가 없음') + ')')
assert cmin(f, 1, HI) == f.subs(x, 4) != A3 and cmin(f, 2, HI) != A3
abl("(3)의 구간 왼쪽 끝 '0'", f'필요(1로 두면 {cmin(f, 1, HI)}, 2로 두면 {cmin(f, 2, HI)})')

# ---- 오답·오개념 경로
W = S2['wrong']
fh = [g_ for g_, k_ in cands if k_ < 0][0]; assert sp.expand(fh - ((x - 2)**2 * (x - 5) + 3)) == 0     # 습관: f(2)=3
assert ((x - 2) * (x - 4)).subs(x, 6) == 8 and r'\(8\)' in W and f.subs(x, 6) == 13 and r'\(13\)' in W
assert sp.limit(NUM(fh) / (x - 2)**2, x, 2) == -18 and r'\(-18\)' in W and (2 - 5) == -3 and r'\(-3\)' in W
assert cmin(fh, LO, HI) == fh.subs(x, 0) == -17 and r'\(-17\)' in W and fh.subs(x, 4) == -1 and r'\(-1\)' in W
assert f.subs(x, 4) == -7 and r'f(4)=-7' in W and ((x - 2)**2 * (x - 5)).subs(x, 0) == -20 and r'\(-20\)' in W and r'f(6)=13' in W
assert A1 not in (8, 13) and A2 not in (-18, -3) and A3 not in (-17, -7, -1, -20, 13)
print('오답 경로 OK: (1) 8, 13 · (2) -18, -3 · (3) -17, -7, -1, -20, 13')
print('오개념: f(2)=3 습관 → (2) -18, (3) -17 · 남은 인수의 극한 누락 → (2) -3 · 극솟값만 → (3) -7 → 정답과 다름')

# ---- 형식
for k_ in ('body', 'cond', 'after', 'subs', 'ans', 'rubric', 'sol', 'fast', 'wrong', 'note', 'key', 'src', 'var', 'level', 'cand', 'core', 'vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops'):
    assert k_ in S2, k_
assert S2['key'] == 'D45' and S2['bunseok'] is False and S2['cand'] == 'AS2'
assert '<br>' not in txt and '<div' not in txt and '이러한' not in txt and '이와 같은' not in txt and '>' not in txt and '<' not in txt
for wd in ('넓이', '접선', '직선', '교점', '만나', '주기', '수직선', '부등식', '오직', '합', '실근', '절댓값', '최댓값', '개수', '극'):
    assert wd not in txt, wd
allt = ' '.join([S2['fast'], S2['wrong'], S2['note']] + S2['sol'] + S2['rubric'])
assert '중근' not in allt and '이러한' not in allt and '이와 같은' not in allt
print('형식 OK')

# ---- 인쇄 N제·다른 회차 대조
nz = ''
for fn in glob.glob('/home/user/Finale/output/N제/미적분1_기말_N제_0*.md'):
    s = open(fn).read()
    for m_ in re.finditer(r'^## D45\b.*?(?=^## |\Z)', s, re.S | re.M): nz += m_.group(0)
assert nz and r'f(x)-2' in nz
assert r'\{f(x)\}^2' not in nz and '양수' not in nz and '닫힌구간' not in nz and '-23' not in nz
print('N제 D45 절 대조 OK: 분자의 {f(x)}^2, 양수 k, 닫힌구간, -23 없음')
hits = []
for fn in glob.glob(os.path.join(HERE, '..', '..', '*', 'parts', 'p*.py')):
    if os.path.abspath(fn).startswith(os.path.abspath(os.path.join(HERE, '..')) + os.sep) or 'verify' in os.path.basename(fn): continue
    s = open(fn).read()
    if r'\{f(x)\}^2-9}{(x-2)^2}' in s or '(x-2)^2(x-5)-3' in s: hits.append(os.path.relpath(fn, HERE))
print('다른 회차의 같은 수치 설정:', hits); assert not hits

# ---- 같은 회차 다른 parts와 겹침(있는 파일만)
for fn in sorted(glob.glob(os.path.join(HERE, 'p*.py'))):
    bn = os.path.basename(fn)
    if bn == 'p7b.py' or bn.startswith('verify'): continue
    ns2 = {}
    try: exec(open(fn).read(), ns2)
    except Exception as e: print(f'겹침 대조 {bn}: 읽기 실패({type(e).__name__})'); continue
    for nm in ('ITEMS', 'SITEMS'):
        for n_, it in ns2.get(nm, {}).items():
            t_ = it.get('body', '') + ''.join(v_ for _, v_ in it.get('cond', [])) + (it.get('after') or '')
            flags = [w_ for w_ in (r'\lim', '열린구간', '닫힌구간', '최댓값', '\\}^2', '양수', ')^2}', '삼차함수', '극소', '극대', '모든 \\(x\\)에서') if w_ in t_]
            print(f'겹침 대조 {bn} {n_}번({it.get("key")}): {flags if flags else "닿는 낱말 없음"}')
print('ALL OK')
