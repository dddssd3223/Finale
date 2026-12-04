# -*- coding: utf-8 -*-
# A18 (16회 18번 후보, 원문 I33, db_ref 'I33 킬러 설계A') 검증
# 원문 풀이 · 항등식을 만족시키는 (k, f) 전수(계수 비교 + 차수별 직접 풀이) · 정답 유일 · 선지 등차 · 오답 경로 재현
# · 조건 빼 보기 · 원문 설정 줄 시험 · 문장 길이 · 원문·N제 골격
import os, re, sys, html
import sympy as sp
from sympy import Rational as R
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/user/Finale/template/db/parts')
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
sys.path.insert(0, os.path.join(HERE, '..', '..', '지침'))
import items_final as F
x, t, k = sp.symbols('x t k', real=True)
ns = {}; exec(open(os.path.join(HERE, 'p6.py')).read(), ns)
it = ns['ITEMS'][18]
assert it['cand'] == 'A18' and it['key'] == 'I33' and it['ans'] == 2 and it['db_ref'] == 'I33 킬러 설계A'
assert it['core']['axis'] == '②' and set(it['core']) == {'axis', 'setting', 'principle', 'new'}
assert it['level'] == '최상' and it['effect'] == '어려워짐' and it['bunseok'] is False and '함정 추가' not in it['vtype']
assert set(it['ops']) & {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}      # 분담표: 계수 ●
assert [c[0] for c in it['cond']] == ['가', '나'] and 'bogi' not in it  # 분담표: 상자 원문대로((가)(나))
full = it['body'] + ' ' + ' '.join(c[1] for c in it['cond'])
for s_ in (r"다항함수 \(f(x)\)의 한 부정적분을 \(F(x)\)라 하자", r"상수 \(k\)", r"k\{F(x)-F(1)\}=(x-1)\{f(x)+f(1)\}",
           r"\(f(0)=-2\)", r"\(f(4)=-18\)", r"\(f(-1)&lt;0\)", r"\(f(k)\)의 값은?"):
    assert s_ in full, s_
for w_ in ('오직', '이러한', '이와 같은', '최댓값', '최솟값', '<img', '<br', '<div', '가능한 모든', '합은', '넓이', '접선', '수직선', '개수', '정수', '자연수', '\\int'):
    assert w_ not in full, w_
assert not any(ln.startswith((' ', '\t')) for ln in full.split('\n'))   # 들여쓴 줄 없음
for kk in ('sol', 'fast', 'wrong', 'note', 'var', 'body'):
    assert not re.search(r'\\\([^)]*?[<>]', it[kk]), kk
for kk in ('setting', 'principle', 'new'):
    assert not re.search(r'\\\([^)]*?[<>]', it['core'][kk]), kk
for _, c in it['cond']:
    assert not re.search(r'\\\([^)]*?[<>]', c)
# core·머리 주석에 정답·풀이 요지가 없는지(정해지는 k·차수·식·갈래를 나누는 식·정답)
head = open(os.path.join(HERE, 'p6.py')).read().split('ITEMS = {')[0].split('\n', 1)[1]      # 첫 줄(coding 표시) 제외
for bad in ('k=3', 'k=2', 'f(1)=0', '(x-1)^', '-8', '이차', '-4x', 'x=1', '홀', '짝', '두 갈래', '갈래 ('):
    assert bad not in it['core']['new'] and bad not in head, bad
CH = [sp.Integer(v) for v in it['choices']]
V0, V4 = -2, -18                                                        # 본문 수치: f(0)=-2, f(4)=-18

def identity_gap(kv, fx):
    """k{F(x)-F(1)}-(x-1){f(x)+f(1)} (전개식). 0이면 (가) 성립."""
    Fx = sp.integrate(fx, x)
    return sp.expand(kv*(Fx - Fx.subs(x, 1)) - (x - 1)*(fx + fx.subs(x, 1)))

# ---------- 원문 I33 ----------
m_, n_ = sp.symbols('m_ n_', real=True)
fo = m_*x + n_
assert identity_gap(2, fo) == 0                                          # 일차 이하는 모두 원문 (가)를 만족
for deg in (2, 3, 4):                                                    # 이차 이상은 불가
    cs = sp.symbols('c0:%d' % (deg + 1), real=True)
    fg = sum(cs[i]*x**i for i in range(deg + 1))
    sol_o = sp.solve(sp.Poly(identity_gap(2, fg), x).coeffs(), cs[2:], dict=True)
    assert sol_o == [{c: 0 for c in cs[2:]}], sol_o
p1 = sp.symbols('p1', real=True)                                         # f(1)=p1, f(0)=4 -> f(3)=3p1-8
f3 = (fo.subs(sp.solve([fo.subs(x, 0) - 4, fo.subs(x, 1) - p1], [m_, n_]))).subs(x, 3)
assert sp.expand(f3 - (3*p1 - 8)) == 0 and (3*2 - 8)*(3*(-2) - 8) == 28
assert F.I['I33'][2] == '④' and F.I['I33'][1][3] == '28'
print('원문 I33: f는 일차 이하, f(3)=3f(1)-8, -14<=f(3)<=-2, 곱 28 (④) OK')

# ---------- 변형: (가)를 만족시키는 (k, f) 전수 ----------
# f(x)=sum b_j (x-1)^j 로 쓰면 (가) <=> (k-2)b_0=0, (k-1-j)b_j=0 (j>=1)
N = 9
bs = sp.symbols('b0:%d' % (N + 1), real=True)
fg = sum(bs[j]*(x - 1)**j for j in range(N + 1))
dgap = sp.expand(((k - 1)*fg - fg.subs(x, 1) - (x - 1)*sp.diff(fg, x)).subs(x, t + 1))     # 미분한 식의 차
pc = sp.Poly(dgap, t)
assert sp.expand(pc.coeff_monomial(1) - (k - 2)*bs[0]) == 0
for j in range(1, N + 1):
    assert sp.expand(pc.coeff_monomial(t**j) - (k - 1 - j)*bs[j]) == 0
assert sp.expand(sp.diff(identity_gap(k, fg), x) - ((k - 1)*fg - fg.subs(x, 1) - (x - 1)*sp.diff(fg, x))) == 0   # (가)의 미분 = ㉠
assert identity_gap(k, fg).subs(x, 1) == 0                                # x=1에서 양변 0 → (가) <=> ㉠
print('(가) <=> (k-1)f(x)-f(1)=(x-1)f\'(x) <=> (k-2)b_0=0, (k-1-j)b_j=0 (f=Σb_j(x-1)^j, 9차까지 식으로 확인) OK')

sols = []      # (k, f) 가운데 f(0)=-2, f(4)=-18을 만족시키는 것 모두
# 갈래 (i) k=2: b_j=0 (j>=2), b_0·b_1 자유 → 일차 이하
pp, mm = sp.symbols('pp mm', real=True)
fI = pp + mm*(x - 1)
assert identity_gap(2, fI) == 0
sI = sp.solve([fI.subs(x, 0) - V0, fI.subs(x, 4) - V4], [pp, mm], dict=True)
assert len(sI) == 1
fI0 = sp.expand(fI.subs(sI[0])); assert fI0 == -4*x - 2
sols.append((sp.Integer(2), fI0))
# 갈래 (ii) k≠2: b_0=0. k-1=n(자연수 n>=2)이면 f=a(x-1)^n, 아니면 f=0(f(0)=-2에 어긋남). n=1은 k=2라 (i)에 들어 있음
a_ = sp.symbols('a_', real=True)
for n in range(2, 61):
    fn = a_*(x - 1)**n
    if n <= 8: assert identity_gap(n + 1, fn) == 0
    av = sp.Integer(V0)/(-1)**n                                           # f(0)=-2
    if av*3**n == V4: sols.append((sp.Integer(n + 1), sp.expand(fn.subs(a_, av))))
assert all(abs(V0)*3**n > abs(V4) for n in range(3, 200))                 # n>=3이면 |f(4)|=2·3^n>18 (n이 커질수록 커짐)
assert len(sols) == 2 and sols[1] == (3, sp.expand(-2*(x - 1)**2)), sols
print(f'f(0)=-2, f(4)=-18까지 만족시키는 (k, f): {[(str(a), str(b)) for a, b in sols]}')
ok = [(kv, fx) for kv, fx in sols if fx.subs(x, -1) < 0]
assert sols[0][1].subs(x, -1) == 2 and sols[1][1].subs(x, -1) == -8
assert ok == [(3, sp.expand(-2*(x - 1)**2))]
K0, F0 = ok[0]
assert identity_gap(K0, F0) == 0
ans = F0.subs(x, K0)
assert ans == -8 and CH[it['ans'] - 1] == ans
print(f'f(-1)<0까지: k={K0}, f(x)={sp.factor(F0)} 하나, f(k)={ans} OK')

# 교차 확인: 차수 4 이하의 일반 다항식과 미지수 k로 직접 풀기(계수 비교식을 쓰지 않음)
cs = sp.symbols('c0:5', real=True)
fg4 = sum(cs[i]*x**i for i in range(5))
eqs = sp.Poly(identity_gap(k, fg4), x).coeffs() + [fg4.subs(x, 0) - V0, fg4.subs(x, 4) - V4]
raw = sp.solve(eqs, [k] + list(cs), dict=True)
got = sorted({(s[k], sp.expand(fg4.subs(s))) for s in raw}, key=lambda z: z[0])
want = [(sp.Integer(2), fI0), (sp.Integer(3), sp.expand(-2*(x - 1)**2)), (sp.Integer(5), sp.expand(-R(2, 9)*(x - 1)**4))]
want = [w for w in want if w[1].subs(x, 0) == V0 and w[1].subs(x, 4) == V4]
assert got == want, (got, want)
print(f'차수 4 이하 직접 풀이: {[(str(a), str(sp.factor(b))) for a, b in got]} (위 전수와 일치) OK')

# ---------- 선지 · 오답 ----------
assert len(set(CH)) == 5 and {CH[i + 1] - CH[i] for i in range(4)} == {2} and it['ans'] == 2     # 오름차순, 공차 2, 정답 ②
w1 = fI0.subs(x, 2)                                                     # -10: 갈래 (i)(k=2)를 f(-1)<0 확인 없이
c2 = sp.solve((a_*(x - 1)).subs(x, 4) - V4, a_)[0]                      # f(1)=0인 일차식을 f(4)만으로
w2 = (c2*(x - 1)).subs(x, 2)                                            # -6 (n=1, k=2)
assert identity_gap(2, c2*(x - 1)) == 0 and (c2*(x - 1)).subs(x, 0) != V0
w3 = F0.subs(x, sp.degree(F0, x))                                       # -2: k를 차수로
w4 = -2*(K0 - 1)                                                        # -4: 제곱 빠뜨림
assert [w1, w2, w3, w4] == [-10, -6, -2, -4] == [int(v) for v in it['wrongs']]
for w in it['wrongs']: assert sp.Integer(w) in CH and sp.Integer(w) != ans
assert set(CH) == {ans, w1, w2, w3, w4}
nums = {int(n) for n in re.findall(r'-?\d+', re.sub(r"\\[a-zA-Z]+|&[a-z]+;|<[^>]+>|\^\d", ' ', full))}
assert nums == {1, 0, -2, 4, -18, -1}, nums
assert ans not in nums and -ans not in nums and ans != 28
print('정답이 본문의 수·원문 답과 같지 않음 OK')
print('정답 = ② -8, 선지 등차(공차 2, 오름차순), 오답 -10(k=2 갈래)·-6(f(1)=0인 일차)·-2(k를 차수로)·-4(계산 실수) 선지 안 OK')

# ---------- 조건 빼 보기 ----------
vals = sorted({fx.subs(x, kv) for kv, fx in sols})
assert vals == [-10, -8]
print(f'ABLATION 18 f(-1)<0: 필요(빼면 k=2, f(x)=-4x-2도 되어 f(k)가 {vals} 둘)')
alt = []
for n in range(2, 7):                                                    # f(0)=-2를 뺌: a·3^n=-18, f(-1)<0
    av = R(V4, 3**n); fx = av*(x - 1)**n
    if fx.subs(x, -1) < 0: alt.append((n + 1, fx.subs(x, n + 1)))
assert len({v for _, v in alt}) >= 2
print(f'ABLATION 18 f(0)=-2: 필요(빼면 (k, f(k))={[(a, str(b)) for a, b in alt]} 등이 모두 됨)')
alt = []
for n in range(2, 7):                                                    # f(4)=-18을 뺌: a(-1)^n=-2, f(-1)<0
    av = sp.Integer(V0)/(-1)**n; fx = av*(x - 1)**n
    if fx.subs(x, -1) < 0: alt.append((n + 1, fx.subs(x, n + 1)))
assert len({v for _, v in alt}) >= 2
print(f'ABLATION 18 f(4)=-18: 필요(빼면 (k, f(k))={[(a, str(b)) for a, b in alt]} 등이 모두 됨)')
assert [s for s in sols if s[0] == 2 and s[1].subs(x, -1) < 0] == []
print('ABLATION 18 계수 k(문자): 필요(원문처럼 2로 두면 f(x)=-4x-2뿐인데 f(-1)=2>0이라 조건을 만족시키는 함수가 없음)')
# (가): 빼면 f(0)=-2, f(4)=-18, f(-1)<0인 다항함수가 한없이 많음
print('ABLATION 18 (가): 필요(빼면 세 함숫값 조건만 남아 f와 k가 정해지지 않음)')

# ---------- 원문 설정 줄 시험(②형: 불통이어야 함) ----------
# 원문 줄: 계수가 2라 f는 일차 이하, f(0)과 f(1)의 범위로 f(3)의 범위. 변형에서 일차 이하로 두면 k=2, f=-4x-2인데 (나)에 어긋나 어떤 값도 확정되지 않는다
assert fI0.subs(x, -1) > 0
# 원리 줄(미분 + 최고차항의 계수 비교)만으로는 k-1=차수까지만: 차수 n인 일반 다항식에서 최고차 계수식은 (k-1-n)c_n
for n in (1, 2, 3):
    cs_ = sp.symbols('d0:%d' % (n + 1), real=True)
    fgn = sum(cs_[i]*x**i for i in range(n + 1))
    lead = sp.Poly(sp.expand((k - 1)*fgn - fgn.subs(x, 1) - (x - 1)*sp.diff(fgn, x)), x).coeff_monomial(x**n)
    assert sp.expand(lead - (k - 1 - n)*cs_[n]) == 0
print('원문 설정 줄(일차 이하로 두기): k=2, f(x)=-4x-2가 되어 f(-1)<0에 어긋남(불통) · 원리 줄(최고차항 비교)은 k-1=차수까지만 줌 OK')

# ---------- 문장 길이 ----------
def plain(s): return html.unescape(re.sub(r'<[^>]+>', '', s))
Lo = len(plain(F.I['I33'][0])); Lm = len(plain(full))
print(f'문장 길이: 원문 {Lo}자, 변형 {Lm}자')
assert Lm >= 0.9*Lo, (Lo, Lm)

# ---------- 원문 · 인쇄 N제 골격 ----------
import dupcheck as DC
sk = lambda s_: set(DC.shingles(DC.skel(DC.norm(s_))))
A_ = sk(full); B2 = sk(F.I['I33'][0])
jd = len(A_ & B2) / len(A_ | B2)
print(f'원문 골격 유사도 {jd:.2f} (관문 0.60 미만)')
assert jd < 0.60
md = open('/home/user/Finale/output/N제/미적분1_기말_N제_06_부정적분과정적분.md').read()
sec = md.split('## I33 (부교재', 1)[1].split('\n## ', 1)[0]
nje = re.findall(r'\*\*(2\d\d)\.\*\*(.*?)(?=\n\n\*\*2\d\d\.\*\*|\Z)', sec, re.S)
assert [n for n, _ in nje] == [str(v) for v in range(221, 230)], [n for n, _ in nje]
for n, body in nje:
    C_ = sk(body); j2 = len(A_ & C_) / len(A_ | C_)
    print(f'  N제 {n}: 골격 {j2:.2f}')
    assert 'k\\{F' not in body and '상수 \\(k\\)' not in body and 'f(k)' not in body      # 계수를 문자로 둔 문항 없음
print('인쇄 N제 I33(221–229): 계수가 모두 수로 고정, 문자 계수 k·f(k) 없음 OK')
print('ALL OK')
