"""イラスト素材セット（下書き Ver0.1 / 2026-12-24）

人物4（HR担当者・経営者/駐在員・現場の社員・監修者）、もの6（給料・期限・書類・工場・スマホ・注意）、表情3（安心・気づく・困る）。
すべてオリジナルのフラットなSVG。記事ごとにAIで絵を作らず、この素材を図解テンプレートで組み合わせるだけにする。
タッチ・色は現地スタッフの確認で決める（TODO 1A-10）。決まったら、この1ファイルを直せば全部の図解が変わる。
"""
SKIN='#F2C9A5'; HAIR='#2B2B33'; DEEP='#1E3F3A'; TEAL='#279F9F'; ORG='#E8A65D'; RED='#B3402A'; CREAM='#FFF6EA'
def person(x,y,s=1,top=TEAL,hair='bob',face='smile',acc=None):
    g=f'<g transform="translate({x},{y}) scale({s})">'
    g+=f'<path d="M-46 120 C -46 70 -26 52 0 52 C 26 52 46 70 46 120 Z" fill="{top}"/>'
    g+=f'<path d="M-12 52 L0 70 L12 52 Z" fill="#fff"/>'
    g+=f'<rect x="-9" y="34" width="18" height="20" rx="6" fill="{SKIN}"/>'
    g+=f'<circle cx="0" cy="18" r="26" fill="{SKIN}"/>'
    if hair=='bob': g+=f'<path d="M-28 22 C -32 -14 32 -14 28 22 C 28 6 18 -4 0 -4 C -18 -4 -28 6 -28 22 Z" fill="{HAIR}"/><path d="M-28 22 C -30 34 -26 44 -20 46 L-22 20 Z" fill="{HAIR}"/><path d="M28 22 C 30 34 26 44 20 46 L22 20 Z" fill="{HAIR}"/>'
    elif hair=='short': g+=f'<path d="M-26 14 C -28 -12 28 -14 27 12 C 20 2 6 -2 -8 2 C -16 4 -22 8 -26 14 Z" fill="{HAIR}"/>'
    elif hair=='gray': g+=f'<path d="M-26 14 C -28 -12 28 -14 27 12 C 20 2 6 -2 -8 2 C -16 4 -22 8 -26 14 Z" fill="#9AA3A8"/>'
    if face=='smile': g+='<circle cx="-9" cy="18" r="2.6" fill="#2B2B33"/><circle cx="9" cy="18" r="2.6" fill="#2B2B33"/><path d="M-8 28 Q0 35 8 28" stroke="#2B2B33" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    elif face=='wow': g+='<circle cx="-9" cy="17" r="3" fill="#2B2B33"/><circle cx="9" cy="17" r="3" fill="#2B2B33"/><ellipse cx="0" cy="30" rx="4" ry="5" fill="#2B2B33"/>'
    elif face=='worry': g+='<circle cx="-9" cy="18" r="2.6" fill="#2B2B33"/><circle cx="9" cy="18" r="2.6" fill="#2B2B33"/><path d="M-8 31 Q0 25 8 31" stroke="#2B2B33" stroke-width="2.4" fill="none" stroke-linecap="round"/><path d="M-15 8 L-4 11 M15 8 L4 11" stroke="#2B2B33" stroke-width="2" stroke-linecap="round"/>'
    if acc=='tie': g+=f'<path d="M0 60 L-5 70 L0 96 L5 70 Z" fill="{RED}"/>'
    if acc=='badge': g+=f'<rect x="12" y="74" width="20" height="14" rx="3" fill="#fff"/><rect x="15" y="78" width="14" height="2.5" fill="{TEAL}"/>'
    if acc=='helmet': g+=f'<path d="M-29 10 C -29 -18 29 -18 29 10 Z" fill="{ORG}"/><rect x="-33" y="8" width="66" height="7" rx="3" fill="{ORG}"/>'
    return g+'</g>'
def env(x,y,s=1):  # 給料袋
    return f'<g transform="translate({x},{y}) scale({s})"><rect x="-40" y="-28" width="80" height="56" rx="8" fill="{CREAM}" stroke="{ORG}" stroke-width="4"/><path d="M-40 -24 L0 6 L40 -24" fill="none" stroke="{ORG}" stroke-width="4"/><circle cx="0" cy="12" r="11" fill="{ORG}"/><text x="0" y="17" font-size="14" font-weight="900" fill="#fff" text-anchor="middle">đ</text></g>'
def cal(x,y,s=1,txt='1'):
    return f'<g transform="translate({x},{y}) scale({s})"><rect x="-34" y="-30" width="68" height="64" rx="10" fill="#fff" stroke="{DEEP}" stroke-width="4"/><rect x="-34" y="-30" width="68" height="18" rx="9" fill="{RED}"/><rect x="-34" y="-20" width="68" height="8" fill="{RED}"/><rect x="-20" y="-38" width="6" height="14" rx="3" fill="{DEEP}"/><rect x="14" y="-38" width="6" height="14" rx="3" fill="{DEEP}"/><text x="0" y="24" font-size="30" font-weight="900" fill="{DEEP}" text-anchor="middle">{txt}</text></g>'
def doc(x,y,s=1):
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M-30 -40 H18 L32 -26 V40 H-30 Z" fill="#fff" stroke="{DEEP}" stroke-width="4" stroke-linejoin="round"/><path d="M18 -40 V-26 H32" fill="none" stroke="{DEEP}" stroke-width="4"/><path d="M-18 -16 H18 M-18 -2 H18 M-18 12 H6" stroke="#9AB5B2" stroke-width="4" stroke-linecap="round"/><circle cx="18" cy="28" r="11" fill="{RED}"/><path d="M13 28 L17 32 L24 24" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/></g>'
def factory(x,y,s=1):
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M-48 40 V-4 L-24 -18 V-4 L0 -18 V-4 L24 -18 V40 Z" fill="#DCE6E5" stroke="{DEEP}" stroke-width="4" stroke-linejoin="round"/><rect x="26" y="-40" width="16" height="80" fill="#DCE6E5" stroke="{DEEP}" stroke-width="4"/><rect x="-36" y="12" width="14" height="14" fill="{TEAL}"/><rect x="-12" y="12" width="14" height="14" fill="{TEAL}"/></g>'
def phone(x,y,s=1):
    return f'<g transform="translate({x},{y}) scale({s})"><rect x="-24" y="-42" width="48" height="84" rx="10" fill="{DEEP}"/><rect x="-19" y="-34" width="38" height="62" rx="4" fill="#E7F5F3"/><rect x="-13" y="-26" width="26" height="6" rx="3" fill="{TEAL}"/><rect x="-13" y="-14" width="20" height="5" rx="2.5" fill="#9AB5B2"/><circle cx="0" cy="35" r="3" fill="#fff"/></g>'
def warn(x,y,s=1):
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M0 -36 L38 30 H-38 Z" fill="#FFD36B" stroke="{DEEP}" stroke-width="4" stroke-linejoin="round"/><rect x="-3.5" y="-12" width="7" height="26" rx="3.5" fill="{DEEP}"/><circle cx="0" cy="21" r="4" fill="{DEEP}"/></g>'
def up(x,y,s=1):
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M0 -30 L26 0 H10 V30 H-10 V0 H-26 Z" fill="{RED}"/></g>'


# 役どころ → 人物の描き方
def hr(x, y, s=1, face="smile"):
    return person(x, y, s, top=TEAL, hair="bob", face=face, acc="badge")


def boss(x, y, s=1, face="smile"):
    return person(x, y, s, top=DEEP, hair="gray", face=face, acc="tie")


def worker(x, y, s=1, face="smile"):
    return person(x, y, s, top=ORG, hair="short", face=face, acc="helmet")


def advisor(x, y, s=1, face="smile"):
    return person(x, y, s, top="#5B6E9A", hair="short", face=face, acc="tie")
