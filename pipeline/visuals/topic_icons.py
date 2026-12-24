"""テーマ（トピック・ハブ）ごとのアイコンを作る → site/assets/icons/topic-<テーマ>.svg

法令に詳しくないHR担当者が、文字を読まなくても目当てのテーマを見つけられるようにするための絵。
すべてオリジナルのフラットなSVG（外部の素材は使わない）。色はグループごとにそろえる。
使い方: python3 pipeline/visuals/topic_icons.py
"""
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "site" / "assets" / "icons"
DEEP = "#1E3F3A"

# グループの色（背景, 主色）
G = {
    "money": ("#FFF1DE", "#E08A2E"),
    "insurance": ("#E4F4F1", "#279F9F"),
    "time": ("#E8F0FB", "#3F72C4"),
    "contract": ("#F1EAFB", "#7A55C2"),
    "people": ("#FCE9EF", "#C64B78"),
    "safety": ("#FDECE6", "#C2552E"),
}


def wrap(bg, inner):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96" aria-hidden="true">'
            f'<rect width="96" height="96" rx="26" fill="{bg}"/>{inner}</svg>')


def S(c, w=4):
    return f'fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'


def icons():
    o = {}
    b, c = G["money"]
    # 最低賃金：給料袋と上向き矢印
    o["minimum-wage"] = wrap(b, f'<rect x="18" y="32" width="48" height="36" rx="7" fill="#fff" stroke="{c}" stroke-width="4"/>'
                              f'<path d="M18 35l24 17 24-17" {S(c)}/><circle cx="42" cy="56" r="8" fill="{c}"/>'
                              f'<text x="42" y="60.5" font-family="Arial,sans-serif" font-size="12" font-weight="900" fill="#fff" text-anchor="middle">đ</text>'
                              f'<path d="M74 58V30M65 39l9-9 9 9" {S(DEEP, 4.5)}/>')
    # 賃金・手当・賞与：財布
    o["wages"] = wrap(b, f'<rect x="16" y="30" width="58" height="40" rx="9" fill="#fff" stroke="{c}" stroke-width="4"/>'
                       f'<path d="M22 30l34-12 6 12" {S(c)}/><rect x="56" y="42" width="22" height="16" rx="6" fill="{c}"/><circle cx="64" cy="50" r="3" fill="#fff"/>')
    # 個人所得税：レシートと％
    o["pit"] = wrap(b, f'<path d="M28 16h40v62l-6-4-7 4-7-4-7 4-7-4-6 4z" fill="#fff" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>'
                     f'<path d="M57 34L39 56" {S(DEEP, 4.5)}/><circle cx="40" cy="36" r="4.5" {S(DEEP, 4)}/><circle cx="56" cy="54" r="4.5" {S(DEEP, 4)}/>')
    b, c = G["insurance"]
    # 社会保険：盾とハート
    o["social-insurance"] = wrap(b, f'<path d="M48 14l28 10v20c0 18-12 30-28 38-16-8-28-20-28-38V24z" fill="#fff" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>'
                                  f'<path d="M48 62s-14-8-14-18a8 8 0 0 1 14-5 8 8 0 0 1 14 5c0 10-14 18-14 18z" fill="{c}"/>')
    b, c = G["time"]
    # 労働時間：時計と月
    o["working-hours"] = wrap(b, f'<circle cx="44" cy="50" r="27" fill="#fff" stroke="{c}" stroke-width="4"/>'
                               f'<path d="M44 34v17l11 7" {S(DEEP, 4.5)}/><path d="M74 18a10 10 0 1 0 7 17 12 12 0 0 1-7-17z" fill="{c}"/>')
    # 休日・休暇：カレンダーと太陽
    o["leave"] = wrap(b, f'<rect x="16" y="24" width="52" height="50" rx="8" fill="#fff" stroke="{c}" stroke-width="4"/>'
                       f'<path d="M16 38h52M29 18v12M55 18v12" {S(c)}/><circle cx="42" cy="56" r="8" fill="#F2B544"/>'
                       f'<path d="M74 48l6-6M76 60h8M74 72l6 6" {S("#F2B544", 4)}/>')
    b, c = G["contract"]
    # 労働契約：書類とペン
    o["labor-contract"] = wrap(b, f'<path d="M22 14h34l12 12v56H22z" fill="#fff" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>'
                                f'<path d="M32 36h24M32 48h24M32 60h12" {S(c, 4)}/><path d="M60 72l18-18 6 6-18 18h-6z" fill="{DEEP}"/>')
    # 就業規則：本
    o["work-rules"] = wrap(b, f'<path d="M48 26c-8-6-20-8-30-6v52c10-2 22 0 30 6 8-6 20-8 30-6V20c-10-2-22 0-30 6z" fill="#fff" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>'
                            f'<path d="M48 26v52" {S(c)}/><path d="M26 34h14M26 44h14M56 34h14M56 44h14" {S(DEEP, 3.5)}/>')
    # 解雇・退職：ドアと矢印
    o["termination"] = wrap(b, f'<path d="M24 16h30v64H24z" fill="#fff" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>'
                             f'<circle cx="47" cy="50" r="3" fill="{c}"/><path d="M60 48h22M74 40l8 8-8 8" {S(DEEP, 4.5)}/>')
    b, c = G["people"]
    # 外国人の雇用：地球とパスポート
    o["foreign-workers"] = wrap(b, f'<circle cx="40" cy="44" r="24" fill="#fff" stroke="{c}" stroke-width="4"/>'
                                 f'<path d="M16 44h48M40 20c-9 8-9 40 0 48M40 20c9 8 9 40 0 48" {S(c, 3.5)}/>'
                                 f'<rect x="56" y="46" width="24" height="32" rx="4" fill="{DEEP}"/><circle cx="68" cy="59" r="5" {S("#fff", 2.5)}/>')
    # 労働組合：3人
    o["trade-union"] = wrap(b, f'<circle cx="48" cy="34" r="10" fill="{c}"/><path d="M30 70c0-12 8-20 18-20s18 8 18 20z" fill="{c}"/>'
                             f'<circle cx="24" cy="42" r="8" fill="{DEEP}"/><path d="M10 72c0-10 6-16 14-16 4 0 7 1 9 3" fill="{DEEP}"/>'
                             f'<circle cx="72" cy="42" r="8" fill="{DEEP}"/><path d="M86 72c0-10-6-16-14-16-4 0-7 1-9 3" fill="{DEEP}"/>')
    # 従業員の個人データ：カードと鍵
    o["personal-data"] = wrap(b, f'<rect x="14" y="26" width="50" height="36" rx="6" fill="#fff" stroke="{c}" stroke-width="4"/>'
                               f'<circle cx="30" cy="42" r="6" fill="{c}"/><path d="M42 38h14M42 48h10M22 54h16" {S(c, 3.5)}/>'
                               f'<rect x="58" y="50" width="26" height="22" rx="4" fill="{DEEP}"/><path d="M63 50v-6a8 8 0 0 1 16 0v6" {S(DEEP, 4)}/><circle cx="71" cy="61" r="3" fill="#fff"/>')
    b, c = G["safety"]
    # 労働安全衛生：ヘルメット
    o["safety"] = wrap(b, f'<path d="M18 60a30 30 0 0 1 60 0z" fill="#F2B544" stroke="{DEEP}" stroke-width="4" stroke-linejoin="round"/>'
                        f'<path d="M12 62h72v8H12z" fill="{DEEP}"/><path d="M42 30v14M54 30v14" {S(DEEP, 4)}/>')
    # 労働報告：クリップボードとチェック
    o["reports"] = wrap(b, f'<rect x="22" y="20" width="52" height="62" rx="8" fill="#fff" stroke="{c}" stroke-width="4"/>'
                         f'<rect x="36" y="14" width="24" height="12" rx="4" fill="{DEEP}"/><path d="M34 52l9 9 19-21" {S(c, 5)}/>')
    # 罰則：注意マーク
    o["penalties"] = wrap(b, f'<path d="M48 16l34 60H14z" fill="#FFD36B" stroke="{DEEP}" stroke-width="4" stroke-linejoin="round"/>'
                           f'<path d="M48 38v20" {S(DEEP, 6)}/><circle cx="48" cy="67" r="4" fill="{DEEP}"/>')
    return o


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for k, v in icons().items():
        (OUT / f"topic-{k}.svg").write_text(v, encoding="utf-8")
    print("アイコンを作りました:", len(icons()))


if __name__ == "__main__":
    main()
