"""「いまの結論」のポイントと「会社がやること」に使う絵 → site/assets/icons/act-<名前>.svg
あわせて、ハブで使う人物のイラスト（監修者・HR担当者）を site/assets/illust/ に書き出す。

すべてオリジナルのフラットなSVG（外部の素材は使わない）。記事ごとに絵を作らず、この素材から選ぶだけにする。
各テーマのJSONでは "points"[].icon と "todo_icons" に、ここの名前を書く。
使い方: python3 pipeline/visuals/action_icons.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from illust import advisor, hr, doc, cal  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2] / "site" / "assets"
DEEP = "#1E3F3A"
TEAL = "#279F9F"
ORG = "#E08A2E"
RED = "#C2552E"
BLUE = "#3F72C4"
YEL = "#F2B544"
PUR = "#7A55C2"


def S(c, w=4):
    return f'fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'


def wrap(bg, inner):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96" aria-hidden="true">'
            f'<rect width="96" height="96" rx="28" fill="{bg}"/>{inner}</svg>')


ICONS = {
    # 日付・時間
    "calendar": ("#E8F0FB", f'<rect x="20" y="24" width="56" height="52" rx="9" fill="#fff" stroke="{BLUE}" stroke-width="4"/><path d="M20 38h56M34 18v12M62 18v12" {S(BLUE)}/><rect x="30" y="46" width="10" height="9" rx="2" fill="{BLUE}"/><rect x="44" y="46" width="10" height="9" rx="2" fill="#BFD0EE"/><rect x="58" y="46" width="10" height="9" rx="2" fill="#BFD0EE"/><rect x="30" y="59" width="10" height="9" rx="2" fill="#BFD0EE"/><rect x="44" y="59" width="10" height="9" rx="2" fill="{RED}"/>'),
    "clock": ("#E8F0FB", f'<circle cx="48" cy="50" r="28" fill="#fff" stroke="{BLUE}" stroke-width="4"/><path d="M48 34v17l12 7" {S(DEEP, 5)}/>'),
    "alarm": ("#FDECE6", f'<circle cx="48" cy="52" r="26" fill="#fff" stroke="{RED}" stroke-width="4"/><path d="M48 38v15l9 6" {S(DEEP, 5)}/><path d="M22 28l10-8M74 28l-10-8M34 80l-5 6M62 80l5 6" {S(RED, 4)}/>'),
    "sun": ("#FFF6DD", f'<circle cx="48" cy="48" r="15" fill="{YEL}"/><path d="M48 18v9M48 69v9M18 48h9M69 48h9M27 27l6 6M63 63l6 6M69 27l-6 6M33 63l-6 6" {S(YEL, 5)}/>'),
    # お金・計算
    "money": ("#FFF1DE", f'<rect x="14" y="30" width="60" height="38" rx="8" fill="#fff" stroke="{ORG}" stroke-width="4"/><circle cx="44" cy="49" r="10" fill="{ORG}"/><text x="44" y="54" font-family="Arial,sans-serif" font-size="14" font-weight="900" fill="#fff" text-anchor="middle">đ</text><path d="M74 40h8v34H26v-6" {S(ORG, 4)}/>'),
    "coin-up": ("#FFF1DE", f'<ellipse cx="38" cy="68" rx="20" ry="7" fill="{ORG}"/><rect x="18" y="52" width="40" height="16" fill="{ORG}"/><ellipse cx="38" cy="52" rx="20" ry="7" fill="#F7C489"/><ellipse cx="38" cy="44" rx="20" ry="7" fill="{ORG}"/><rect x="18" y="36" width="40" height="8" fill="{ORG}"/><ellipse cx="38" cy="36" rx="20" ry="7" fill="#F7C489"/><path d="M74 70V26M64 36l10-10 10 10" {S(DEEP, 5)}/>'),
    "calc": ("#FFF1DE", f'<rect x="26" y="16" width="44" height="64" rx="8" fill="#fff" stroke="{ORG}" stroke-width="4"/><rect x="33" y="24" width="30" height="12" rx="3" fill="{DEEP}"/><g fill="{ORG}"><circle cx="38" cy="47" r="4"/><circle cx="48" cy="47" r="4"/><circle cx="58" cy="47" r="4"/><circle cx="38" cy="58" r="4"/><circle cx="48" cy="58" r="4"/><circle cx="58" cy="58" r="4"/><circle cx="38" cy="69" r="4"/><circle cx="48" cy="69" r="4"/></g><rect x="54" y="65" width="8" height="8" rx="2" fill="{RED}"/>'),
    "percent": ("#FFF1DE", f'<circle cx="48" cy="48" r="30" fill="#fff" stroke="{ORG}" stroke-width="4"/><path d="M62 33L34 63" {S(DEEP, 5)}/><circle cx="36" cy="37" r="6" {S(DEEP, 4)}/><circle cx="60" cy="59" r="6" {S(DEEP, 4)}/>'),
    # 書類・手続き
    "doc": ("#F1EAFB", f'<path d="M26 16h32l12 12v52H26z" fill="#fff" stroke="{PUR}" stroke-width="4" stroke-linejoin="round"/><path d="M58 16v12h12" {S(PUR)}/><path d="M36 42h24M36 52h24M36 62h14" {S("#B9A6E0", 4)}/>'),
    "doc-edit": ("#F1EAFB", f'<path d="M22 16h32l12 12v52H22z" fill="#fff" stroke="{PUR}" stroke-width="4" stroke-linejoin="round"/><path d="M32 40h22M32 50h22M32 60h12" {S("#B9A6E0", 4)}/><path d="M56 76l20-20 7 7-20 20h-7z" fill="{DEEP}"/>'),
    "list": ("#E4F4F1", f'<rect x="22" y="18" width="52" height="62" rx="8" fill="#fff" stroke="{TEAL}" stroke-width="4"/><rect x="36" y="12" width="24" height="12" rx="4" fill="{DEEP}"/><path d="M32 40l4 4 7-8M32 56l4 4 7-8" {S(TEAL, 4)}/><path d="M50 41h14M50 57h14M33 70h31" {S("#9AB5B2", 4)}/>'),
    "send": ("#E4F4F1", f'<rect x="14" y="30" width="44" height="40" rx="6" fill="#fff" stroke="{TEAL}" stroke-width="4"/><path d="M14 34l22 16 22-16" {S(TEAL)}/><path d="M60 50h24M74 40l10 10-10 10" {S(DEEP, 5)}/>'),
    "sign": ("#F1EAFB", f'<rect x="16" y="22" width="52" height="56" rx="6" fill="#fff" stroke="{PUR}" stroke-width="4"/><path d="M26 62c6-10 10-10 12-2s6 6 10-4 8 0 12 2" {S(DEEP, 3.5)}/><path d="M26 70h34" {S("#B9A6E0", 3)}/><circle cx="72" cy="30" r="12" fill="{RED}"/><path d="M66 30l4 4 8-8" {S("#fff", 3)}/>'),
    "search": ("#E4F4F1", f'<circle cx="42" cy="42" r="20" fill="#fff" stroke="{TEAL}" stroke-width="5"/><path d="M57 57l18 18" {S(DEEP, 8)}/><path d="M34 42l6 6 10-11" {S(TEAL, 4)}/>'),
    "refresh": ("#E4F4F1", f'<path d="M70 44a22 22 0 0 0-40-10" {S(TEAL, 5)}/><path d="M28 22v13h13" {S(TEAL, 5)}/><path d="M26 52a22 22 0 0 0 40 10" {S(DEEP, 5)}/><path d="M68 74V61H55" {S(DEEP, 5)}/>'),
    # 人・会社
    "people": ("#FCE9EF", f'<circle cx="48" cy="34" r="10" fill="#C64B78"/><path d="M30 72c0-12 8-20 18-20s18 8 18 20z" fill="#C64B78"/><circle cx="24" cy="42" r="8" fill="{DEEP}"/><path d="M10 74c0-10 6-16 14-16 4 0 7 1 9 3" fill="{DEEP}"/><circle cx="72" cy="42" r="8" fill="{DEEP}"/><path d="M86 74c0-10-6-16-14-16-4 0-7 1-9 3" fill="{DEEP}"/>'),
    "person-check": ("#FCE9EF", f'<circle cx="40" cy="34" r="13" fill="#C64B78"/><path d="M16 78c0-16 10-26 24-26s24 10 24 26z" fill="#C64B78"/><circle cx="70" cy="62" r="14" fill="{DEEP}"/><path d="M63 62l5 5 9-10" {S("#fff", 3.5)}/>'),
    "megaphone": ("#FCE9EF", f'<path d="M20 42h12l30-16v44L32 54H20z" fill="#fff" stroke="#C64B78" stroke-width="4" stroke-linejoin="round"/><path d="M30 54l5 18h9l-4-18" {S(DEEP, 4)}/><path d="M70 38c4 4 4 16 0 20M76 32c8 8 8 24 0 32" {S("#C64B78", 4)}/>'),
    "globe": ("#FCE9EF", f'<circle cx="48" cy="48" r="28" fill="#fff" stroke="#C64B78" stroke-width="4"/><path d="M20 48h56M48 20c-11 9-11 47 0 56M48 20c11 9 11 47 0 56" {S("#C64B78", 3.5)}/>'),
    # 安全・データ・注意
    "lock": ("#FCE9EF", f'<rect x="24" y="44" width="48" height="36" rx="8" fill="{DEEP}"/><path d="M34 44v-9a14 14 0 0 1 28 0v9" {S(DEEP, 6)}/><circle cx="48" cy="60" r="5" fill="#fff"/><rect x="46" y="62" width="4" height="9" rx="2" fill="#fff"/>'),
    "alert": ("#FFF6DD", f'<path d="M48 16l34 60H14z" fill="#FFD36B" stroke="{DEEP}" stroke-width="4" stroke-linejoin="round"/><path d="M48 38v20" {S(DEEP, 6)}/><circle cx="48" cy="67" r="4" fill="{DEEP}"/>'),
    "shield": ("#E4F4F1", f'<path d="M48 14l28 10v20c0 18-12 30-28 38-16-8-28-20-28-38V24z" fill="#fff" stroke="{TEAL}" stroke-width="4" stroke-linejoin="round"/><path d="M36 48l8 8 16-17" {S(TEAL, 5)}/>'),
    "hospital": ("#FDECE6", f'<rect x="18" y="28" width="60" height="50" rx="8" fill="#fff" stroke="{RED}" stroke-width="4"/><path d="M38 28V20h20v8" {S(RED, 4)}/><path d="M48 40v26M35 53h26" {S(RED, 7)}/>'),
    "training": ("#FDECE6", f'<rect x="14" y="18" width="60" height="40" rx="5" fill="#fff" stroke="{RED}" stroke-width="4"/><path d="M24 30h26M24 40h18" {S("#E5A28C", 4)}/><path d="M56 48l8-14" {S(DEEP, 3)}/><circle cx="70" cy="58" r="8" fill="{DEEP}"/><path d="M56 86c0-10 6-16 14-16s14 6 14 16z" fill="{DEEP}"/><path d="M60 30l10 0" {S(YEL, 5)}/>'),
}


def illustrations():
    """ハブの見出し横に置く人物。監修者（いまの結論）、HR担当者（会社がやること）"""
    a = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 200" aria-hidden="true">'
         f'<circle cx="110" cy="112" r="84" fill="#E4F4F1"/>{advisor(110, 52, 1.1)}'
         f'<g transform="translate(176,40)"><rect x="-30" y="-24" width="60" height="44" rx="12" fill="#fff" stroke="#279F9F" stroke-width="3"/>'
         f'<path d="M-14 20l-8 12 18-12" fill="#fff" stroke="#279F9F" stroke-width="3" stroke-linejoin="round"/>'
         f'<path d="M-14 -2l8 8 18-18" fill="none" stroke="#279F9F" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g></svg>')
    h = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 200" aria-hidden="true">'
         f'<circle cx="104" cy="112" r="84" fill="#F7EFE3"/>{hr(92, 52, 1.1)}{doc(166, 120, 0.8)}{cal(170, 46, 0.6, "!")}</svg>')
    return {"hub-now.svg": a, "hub-todo.svg": h}


def main():
    (ROOT / "icons").mkdir(parents=True, exist_ok=True)
    for k, (bg, inner) in ICONS.items():
        (ROOT / "icons" / f"act-{k}.svg").write_text(wrap(bg, inner), encoding="utf-8")
    for k, v in illustrations().items():
        (ROOT / "illust" / k).write_text(v, encoding="utf-8")
    print("絵を作りました:", len(ICONS), "＋人物", len(illustrations()))


if __name__ == "__main__":
    main()
