# -*- coding: utf-8 -*-
# 32회 기말 모의고사 18번 · 타학교 2학기 기말 외부형 킬러를 그대로(실전 동형, 사용자 2026-12-11)
# 문제 글은 저장소 밖(../../외부문항/ext18.json, .gitignore)에서 읽는다 — 타학교 시험지 글을 공개 저장소에 올리지 않는다.
import json as _j, os as _o, re as _re
_PP = globals().get('_P') or _o.path.join(_o.getcwd(), 'parts')   # content3는 _P를 주고, checkpart 등은 회차 폴더에서 실행
_R = _o.path.basename(_o.path.dirname(_o.path.abspath(_PP))).replace('회', '')
_E = _j.load(open('/home/user/Finale/output/build/기말/외부문항/ext18.json'))[_R]
_t = _re.sub(r'\s*\[\d+(\.\d+)?점\]\s*$', '', _E['text'].strip())
if _t.startswith('\\(f(x)='): _t = '함수 ' + _t
_lt = lambda s: _re.sub(r'\\\([\s\S]+?\\\)', lambda m: m.group(0).replace('<', '&lt;').replace('>', '&gt;'), s)
_t = _lt(_t)
_af = _lt(_re.sub(r'\s*\[\d+(\.\d+)?점\]\s*$', '', (_E.get('after') or '').strip()))
_ch = [(_re.sub(r'^\\\((.*)\\\)$', r'\1', c.strip())) for c in _E['choices']]
ITEMS = {
    18: dict(
        body=_t,
        cond=[(c[0].strip('()'), _lt(c[1])) for c in (_E.get('cond') or [])],
        after=_af,
        choices=_ch,
        ans=_E['ans_no'],
        key='EXT', src=f"타학교 기출(외부 문항): {_E['school']} {(str(_E['year']) + ' ') if _E.get('year') else ''}2학기 기말 {_E['num']}번",
        author='external', level='최상', vtype=['외부 문항'], effect='외부', bunseok=False,
        var=f"[외부 문항] {_E['school']} {(str(_E['year']) + ' ') if _E.get('year') else ''}2학기 기말 {_E['num']}번을 그대로 실음(배점만 5.2점). 소재: {_E.get('topic', '')}",
        sol=_E['sol'].replace('\n', '<br>'), fast='', wrong='', wrongs=[],
        note='실전 동형 18번 외부 문항 자리(사용자 2026-12-11). 원문 그대로라 변형·오답 설계 없음.'),
}
