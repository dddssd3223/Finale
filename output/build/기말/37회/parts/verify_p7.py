# -*- coding: utf-8 -*-
# 37회 서답형1 검증 · author='claude'
# 두 답 · 유일성 · 원문 I7 직접 풀이 · 원문 형태 · 조건 빼 보기 · 오답 경로 · 형식 · N제·다른 회차 대조
# 실행: 37회 폴더에서 python3 parts/verify_p7.py
import sympy as sp, os, sys, re, glob
x, C1, C2 = sp.symbols('x C1 C2', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7.py')).read(), ns)
S1 = ns['SITEMS']['S1']; assert set(ns['SITEMS']) == {'S1'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

bd = S1['body']; cd = dict(S1['cond']); subs = [q_ for q_, _ in S1['subs']]
txt = bd + ''.join(cd.values()) + S1['after'] + ''.join(subs)
assert bd == r"곡선 \(y=f(x)\) 위의 임의의 점 \((x,\,f(x))\)에서의 접선의 기울기는 다음과 같다."
assert cd['가'] == r"\(x&lt;2\)일 때, \(3x^2-6\)" and cd['나'] == r"\(x\ge2\)일 때, \(-2x+10\)"
assert S1['after'] == r"함수 \(f(x)\)가 실수 전체의 집합에서 연속이고, \(f(0)=0\)일 때, 다음 물음에 답하시오."
assert subs == [r"\(f(2)\)의 값을 구하시오.", r"\(f(3)\)의 값을 구하시오."]
assert [p for _, p in S1['subs']] == ['5점, 풀이 과정을 쓰시오.'] * 2

def solve_pw(dL, dR, bnd, base=(0, 0), cont=True):
    """x<bnd에서 f'=dL, x>=bnd에서 f'=dR, 연속, f(base[0])=base[1] 인 f의 (왼쪽 식, 오른쪽 식). 해가 하나임도 확인."""
    fL = sp.integrate(dL, x) + C1; fR = sp.integrate(dR, x) + C2
    eqs = [sp.Eq((fL if base[0] < bnd else fR).subs(x, base[0]), base[1])]
    if cont: eqs.append(sp.Eq(fL.subs(x, bnd), fR.subs(x, bnd)))
    sol = sp.solve(eqs, [C1, C2], dict=True); assert len(sol) == 1
    return sp.expand(fL.subs(sol[0])), sp.expand(fR.subs(sol[0]))
dL, dR, B = 3 * x**2 - 6, -2 * x + 10, 2
assert dL.subs(x, B) == dR.subs(x, B) == 6          # 경계에서 두 기울기 식의 값 일치(임의의 점에서 접선 존재)
fL, fR = solve_pw(dL, dR, B)
assert fL == x**3 - 6 * x and fR == -x**2 + 10 * x - 20
A1 = fR.subs(x, 2); A2 = fR.subs(x, 3)
assert A1 == fL.subs(x, 2) and (A1, A2) == (-4, 1) and A1 != A2
assert A2 == A1 + sp.integrate(dR, (x, 2, 3))
assert r'\(-4\)' in S1['ans'][0] and r'\(1\)' in S1['ans'][1]
print('S1 OK: x<2에서 f=x^3-6x, x>=2에서 f=-x^2+10x-20 (적분상수 둘 다 하나로 정해짐), (1) f(2)=-4, (2) f(3)=1')

# ---- 원문 I7 직접 풀이: f(1)+f(2)=-9 (④)
bo, cho, anso, _ = F.I['I7']
assert '3x^2-4' in bo and '-4x+3' in bo and cho == ['-6', '-7', '-8', '-9', '-10'] and anso == '④'
oL, oR = solve_pw(3 * x**2 - 4, -4 * x + 3, 1)
assert oR.subs(x, 1) == -3 and oR.subs(x, 2) == -6 and oR.subs(x, 1) + oR.subs(x, 2) == -9 == int(cho[3])
print('I7 원문 OK: f(1)=-3, f(2)=-6, 합 -9')
norm = lambda s: re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', s)).replace('&lt;', '<')
mine = norm(bd + '(가)' + cd['가'] + '(나)' + cd['나'] + S1['after'])
mine = mine.replace('x<2', 'x<1').replace(r'x\ge2', r'x\ge1').replace('3x^2-6', '3x^2-4').replace('-2x+10', '-4x+3').replace('다음물음에답하시오.', '')
orig = norm(bo.replace('x<1', 'x&lt;1')).replace(r'\(f(1)+f(2)\)의값은?', '')
assert mine == orig, (mine, orig)
print('원문 형태 OK: 발문·(가)(나) 꼴 그대로, 경계 1 → 2, 3x^2-4 → 3x^2-6, -4x+3 → -2x+10, 묻는 값(합)은 소문항 둘로')

# ---- 답과 본문 수
BODY = {sp.Integer(v) for v in re.findall(r'\d+', re.sub(r'&[lg]t;|\^\d', '', txt))}
print('본문 수(지수 제외, 절댓값):', sorted(BODY))
assert BODY == {0, 2, 3, 6, 10}, BODY
assert not ({abs(A1), abs(A2)} & BODY)

# ---- 조건 빼 보기
def abl(cn, m_): print(f'ABLATION S1 {cn}: {m_}')
gL = sp.integrate(dL, x) + C1
assert gL.subs(x, 2).has(C1)
abl("'f(0)=0'", '필요(없으면 적분상수가 남아 f(2), f(3)이 정해지지 않음)')
gR = sp.integrate(dR, x) + C2
assert gR.subs(x, 2).has(C2) and gR.subs(x, 3).has(C2)
abl("'연속'", '필요(없으면 x>=2 쪽 적분상수가 남아 f(2), f(3)이 정해지지 않음)')
vL, vR = solve_pw(3 * x**2 - 4, dR, B)
assert (vR.subs(x, 2), vR.subs(x, 3)) != (A1, A2)
abl("(가)의 식 '3x^2-6'", f'필요(원문의 3x^2-4로 두면 f(2)={vR.subs(x, 2)}, f(3)={vR.subs(x, 3)})')
vL, vR = solve_pw(dL, -4 * x + 3, B)
assert vR.subs(x, 2) == A1 and vR.subs(x, 3) != A2
abl("(나)의 식 '-2x+10'", f'필요(원문의 -4x+3으로 두면 f(3)={vR.subs(x, 3)}; (1)은 (가)만으로 정해져 그대로)')
vL, vR = solve_pw(dL, dR, 1)
assert (vR.subs(x, 2), vR.subs(x, 3)) != (A1, A2)
abl("경계 '2'", f'필요(원문의 1로 두면 f(2)={vR.subs(x, 2)}, f(3)={vR.subs(x, 3)})')

# ---- 오답 경로
W = S1['wrong']
r0 = sp.integrate(dR, x)
assert r0.subs(x, 2) == 16 and r'\(16\)' in W
assert (x**3 - 6).subs(x, 2) == 2 and r'\(2\)' in W
assert dL.subs(x, 2) == 6 and r'\(6\)' in W
assert r0.subs(x, 3) == 21 and r'\(21\)' in W
assert (r0 - 4).subs(x, 3) == 17 and r'\(17\)' in W
assert fL.subs(x, 3) == 9 and r'\(9\)' in W
assert dR.subs(x, 3) == 4 and r'\(4\)' in W
assert A1 not in (16, 2, 6) and A2 not in (21, 17, 9, 4)
print('오답 경로 OK: (1) 16, 2, 6 · (2) 21, 17, 9, 4')

# ---- 형식
for k_ in ('body', 'cond', 'after', 'subs', 'ans', 'rubric', 'sol', 'fast', 'wrong', 'note', 'key', 'src', 'var', 'level', 'vtype', 'effect', 'bunseok', 'precedent', 'db_ref', 'ops'):
    assert k_ in S1, k_
assert S1['key'] == 'I7' and S1['bunseok'] is False
assert '<br>' not in txt and '<div' not in txt and '이러한' not in txt and '이와 같은' not in txt and '>' not in txt and '<' not in txt
for wd in ('넓이', '만나', '교점', '주기', '수직선', '극', '부등식', '오직', '합 ', '실근', '증가', '감소', '모든', '절댓값'):
    assert wd not in txt, wd
allt = ' '.join([S1['fast'], S1['wrong'], S1['note']] + S1['sol'] + S1['rubric'])
assert '중근' not in allt and '이러한' not in allt and '이와 같은' not in allt
print('형식 OK')

# ---- 인쇄 N제·다른 회차 대조
nz = ''
for fn in glob.glob('/home/user/Finale/output/N제/미적분1_기말_N제_0*.md'):
    s = open(fn).read()
    for m_ in re.finditer(r'^## I7\b.*?(?=^## |\Z)', s, re.S | re.M): nz += m_.group(0)
assert nz and '3x^2-4' in nz
assert '3x^2-6' not in nz and '-2x+10' not in nz and 'x<2' not in nz and r'x\ge2' not in nz
print('N제 I7 절 대조 OK: 3x^2-6, -2x+10, 경계 2 없음')
hits = []
for fn in glob.glob(os.path.join(HERE, '..', '..', '*', 'parts', 'p*.py')):
    if os.path.abspath(fn).startswith(os.path.abspath(os.path.join(HERE, '..')) + os.sep) or 'verify' in os.path.basename(fn): continue
    s = open(fn).read()
    if ('3x^2-6\\)' in s and '-2x+10' in s) or 'x^3-6x' in s and '-x^2+10x-20' in s: hits.append(os.path.relpath(fn, HERE))
print('다른 회차의 같은 수치 설정:', hits); assert not hits

# ---- 같은 회차 다른 parts와 겹침(있는 파일만)
for fn in sorted(glob.glob(os.path.join(HERE, 'p*.py'))):
    bn = os.path.basename(fn)
    if bn == 'p7.py' or bn.startswith('verify'): continue
    ns2 = {}
    try: exec(open(fn).read(), ns2)
    except Exception as e: print(f'겹침 대조 {bn}: 읽기 실패({type(e).__name__})'); continue
    for nm in ('ITEMS', 'SITEMS'):
        for n_, it in ns2.get(nm, {}).items():
            t_ = it.get('body', '') + ''.join(v_ for _, v_ in it.get('cond', [])) + (it.get('after') or '')
            flags = [w_ for w_ in ('접선', '기울기', '일 때,', '연속', '부정적분', '적분상수') if w_ in t_]
            print(f'겹침 대조 {bn} {n_}번({it.get("key")}): {flags if flags else "닿는 낱말 없음"}')
print('ALL OK')
