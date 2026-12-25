"""実務の解説のサムネイル（記事ごとのオリジナルSVG / 2026-12-25）

今のイラスト（wage・penalty・insurance）と同じタッチ：320x200、うす色の背景と楕円、地面、左右の植物、
立っている人物1〜2人、線の細いフラットなもの。記事ごとに「テーマ色」を変えて、絵の中身を解説の内容に寄せる。
テーマ色はテーマのアイコン（assets/icons/topic-*.svg）と同じ系統にする。

使い方：python3 pipeline/visuals/article_thumbs.py → site/assets/illust/guide-<名前>.svg を書き出す。
記事の JSON の "thumb" に名前（例 "holiday"）を入れると、その絵が使われる。
"""
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "site" / "assets" / "illust"
SKIN = "#F2C9A0"; INK = "#1F2A2A"; PANTS = "#2E3A46"; LINE = "#C9D8DD"; WHITE = "#FFFFFF"

# テーマ色：bg（背景）, blob（楕円）, ground, main（主役の色）, deep（濃い色）, soft（うすい色）
PAL = {
    "region":   dict(bg="#FBF3E9", blob="#F6E4CE", ground="#F1E3D2", main="#E08A2E", deep="#A8641B", soft="#FFE3BF"),
    "holiday":  dict(bg="#FDF7E6", blob="#F8EBC3", ground="#F2E8CC", main="#F2B544", deep="#3F72C4", soft="#FFF0C2"),
    "tax":      dict(bg="#F7F4EA", blob="#EDE5CC", ground="#ECE5D3", main="#C9962B", deep="#1E3F3A", soft="#F6E7BE"),
    "insurance": dict(bg="#EAF5F4", blob="#D5ECE9", ground="#DCEBE8", main="#279F9F", deep="#1E6F6F", soft="#BFE5E1"),
    "overtime": dict(bg="#ECF1FA", blob="#DCE5F5", ground="#DEE5F0", main="#3F72C4", deep="#22407A", soft="#C9D9F3"),
    "contract": dict(bg="#F4F0FB", blob="#E6DDF6", ground="#E7E1F0", main="#7A55C2", deep="#4E3389", soft="#DCCEF4"),
    "leaving":  dict(bg="#FBF0EC", blob="#F5DDD4", ground="#F0E0DA", main="#D9644A", deep="#8E3A28", soft="#F8CDBF"),
    "privacy":  dict(bg="#FBEFF3", blob="#F4DAE3", ground="#F0DFE5", main="#C64B78", deep="#7E2B4B", soft="#F5C9D8"),
}


def plant(x, s=1.0, c1="#8FB59C", c2="#6E9F86"):
    return (f'<g transform="translate({x} 186) scale({s})"><path d="M0 0C-14-10-18-30-8-42C0-30 4-14 0 0z" fill="{c1}"/>'
            f'<path d="M0 0C12-8 20-26 12-38C3-28-2-12 0 0z" fill="{c2}"/><path d="M0 0C-3-16-1-32 5-46" stroke="#5E8A73" stroke-width="2" fill="none"/></g>')


def frame(p, inner, plants=((20, 1.0), (304, 0.9))):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" viewBox="0 0 320 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
            f'<rect width="320" height="200" fill="{p["bg"]}"/><ellipse cx="160" cy="118" rx="120" ry="86" fill="{p["blob"]}"/>'
            f'<rect x="0" y="184" width="320" height="16" fill="{p["ground"]}"/>'
            + "".join(plant(x, s) for x, s in plants) + inner + "</svg>")


def person(cx, shirt, hair="#1F2A2A", style="short", larm=(-20, 124), rarm=(20, 124), face="smile", tie=None, flip=False):
    """足もと y=184 に立つ人物。larm/rarm は手の位置（cx からの相対x, 絶対y）"""
    x = cx
    g = (f'<rect x="{x-10}" y="134" width="8" height="48" rx="3" fill="{PANTS}"/><rect x="{x+2}" y="134" width="8" height="48" rx="3" fill="{PANTS}"/>'
         f'<ellipse cx="{x-6}" cy="184" rx="7" ry="3" fill="{INK}"/><ellipse cx="{x+6}" cy="184" rx="7" ry="3" fill="{INK}"/>')
    if style == "long":
        g += f'<path d="M{x-16} 64Q{x-18} 88 {x-12} 92L{x+12} 92Q{x+18} 88 {x+16} 64z" fill="{hair}"/>'
    g += (f'<path d="M{x-20} 136L{x-22} 96Q{x-20} 84 {x-8} 82L{x+8} 82Q{x+20} 84 {x+22} 96L{x+20} 136z" fill="{shirt}"/>'
          f'<polygon points="{x-6},82 {x+6},82 {x},102" fill="{WHITE}"/>')
    if tie:
        g += f'<path d="M{x} 84l-3 6 3 12 3-12z" fill="{tie}"/>'
    g += (f'<rect x="{x-4}" y="74" width="8" height="9" fill="{SKIN}"/><circle cx="{x}" cy="63" r="13" fill="{SKIN}"/>'
          f'<path d="M{x-13} 64Q{x-14} 47 {x} 47Q{x+14} 47 {x+13} 63Q{x+3} 55 {x-13} 64z" fill="{hair}"/>')
    if face == "smile":
        g += (f'<circle cx="{x-4}" cy="64" r="1.4" fill="{INK}"/><circle cx="{x+4}" cy="64" r="1.4" fill="{INK}"/>'
              f'<path d="M{x-3} 70q3 2.5 6 0" stroke="{INK}" stroke-width="1.4" fill="none" stroke-linecap="round"/>')
    else:  # think
        g += (f'<circle cx="{x-4}" cy="64" r="1.4" fill="{INK}"/><circle cx="{x+4}" cy="64" r="1.4" fill="{INK}"/>'
              f'<path d="M{x-2} 71h5" stroke="{INK}" stroke-width="1.4" stroke-linecap="round"/>')
    for sx, (hx, hy) in ((-18, larm), (18, rarm)):
        sxa = x + sx
        hxa = x + hx
        mx = (sxa + hxa) / 2 + (-4 if sx < 0 else 4)
        my = (90 + hy) / 2 + 6
        g += (f'<path d="M{sxa} 90Q{mx} {my} {hxa} {hy}" stroke="{shirt}" stroke-width="9" stroke-linecap="round" fill="none"/>'
              f'<circle cx="{hxa}" cy="{hy+2}" r="4.5" fill="{SKIN}"/>')
    return g


def coins(x, n, c="#E8C468", e="#C9A445"):
    return "".join(f'<ellipse cx="{x}" cy="{182-6*i}" rx="13" ry="5" fill="{c}" stroke="{e}" stroke-width="1"/>' for i in range(n))


def star(cx, cy, r, fill):
    import math
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f"{cx + rr*math.cos(a):.1f},{cy + rr*math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


# ------------------------------------------------------------------ 絵
def region():  # 最低賃金の地域I〜IV：4色のエリアの地図とピン
    p = PAL["region"]
    shades = ["#E08A2E", "#EDA65A", "#F4C48D", "#F9DDBB"]
    tiles = ""
    for i, (x, y, w, h) in enumerate([(176, 44, 50, 40), (230, 44, 50, 62), (176, 88, 50, 52), (230, 110, 50, 30)]):
        tiles += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{shades[i]}"/>'
        tiles += f'<text x="{x + w/2}" y="{y + h/2 + 5}" font-size="13" font-weight="800" fill="{WHITE if i < 2 else p["deep"]}" text-anchor="middle" font-family="Arial">{"I II III IV".split()[i]}</text>'
    board = f'<rect x="168" y="36" width="120" height="112" rx="10" fill="{WHITE}" stroke="{LINE}"/>' + tiles
    pin = (f'<g transform="translate(262 106) scale(0.7)"><path d="M0 -40c-10 0-17 7-17 16 0 12 17 28 17 28s17-16 17-28c0-9-7-16-17-16z" fill="{p["deep"]}" stroke="#fff" stroke-width="2"/>'
           f'<circle cx="0" cy="-24" r="6" fill="{WHITE}"/></g>')
    money = (f'<rect x="54" y="118" width="52" height="34" rx="6" fill="{p["soft"]}" stroke="{p["main"]}" stroke-width="3"/>'
             f'<circle cx="80" cy="135" r="9" fill="{p["main"]}"/><text x="80" y="140" font-size="12" font-weight="900" fill="#fff" text-anchor="middle" font-family="Arial">đ</text>')
    return frame(p, board + pin + money + person(140, "#2B5C5C", larm=(-22, 124), rarm=(28, 78)) + coins(70, 3))


def holiday():  # 祝日：カレンダーに★2つ、黄色い花（テトの梅）
    p = PAL["holiday"]
    cal = (f'<rect x="178" y="40" width="100" height="92" rx="8" fill="{WHITE}" stroke="{LINE}"/>'
           f'<rect x="178" y="40" width="100" height="18" rx="8" fill="{p["deep"]}"/><rect x="178" y="50" width="100" height="8" fill="{p["deep"]}"/>'
           f'<rect x="192" y="33" width="4" height="13" rx="2" fill="#22407A"/><rect x="260" y="33" width="4" height="13" rx="2" fill="#22407A"/>')
    for r in range(4):
        for c in range(5):
            x, y = 188 + c * 17, 66 + r * 16
            hot = (r, c) in ((1, 3), (3, 1))
            cal += f'<rect x="{x}" y="{y}" width="13" height="11" rx="2" fill="{p["main"] if hot else "#E8EEF7"}"/>'
    cal += star(245, 86, 9, WHITE) + star(211, 118, 9, WHITE)
    # 梅の枝
    br = f'<path d="M40 150C52 120 60 104 84 86M60 112C50 100 46 92 48 80" stroke="#7A5A3A" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
    for (fx, fy) in [(84, 86), (72, 96), (60, 112), (48, 80), (52, 128), (44, 142), (66, 104)]:
        br += "".join(f'<circle cx="{fx + dx}" cy="{fy + dy}" r="3.6" fill="{p["main"]}"/>' for dx, dy in ((0, -4), (4, 0), (0, 4), (-4, 0)))
        br += f'<circle cx="{fx}" cy="{fy}" r="2.2" fill="#E0762E"/>'
    return frame(p, cal + br + person(140, p["deep"], style="long", hair="#3A2A1A", larm=(-26, 80), rarm=(26, 80)))


def tax():  # 個人所得税：％の書類と電卓、コイン
    p = PAL["tax"]
    docs = (f'<path d="M186 42H246L262 58V142H186Z" fill="{WHITE}" stroke="{LINE}" stroke-width="1.5"/><path d="M246 42V58H262" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
            f'<rect x="196" y="56" width="40" height="5" rx="2.5" fill="{p["deep"]}"/>'
            + "".join(f'<rect x="196" y="{70 + i*11}" width="{54 - (i % 2) * 14}" height="4" rx="2" fill="#D9DFD9"/>' for i in range(5))
            + f'<circle cx="244" cy="124" r="15" fill="{p["main"]}"/><text x="244" y="130" font-size="16" font-weight="900" fill="#fff" text-anchor="middle" font-family="Arial">%</text>')
    calc = (f'<rect x="54" y="98" width="46" height="62" rx="7" fill="{p["deep"]}"/><rect x="60" y="104" width="34" height="14" rx="3" fill="#DDEFE9"/>'
            + "".join(f'<rect x="{60 + c*12}" y="{124 + r*11}" width="9" height="8" rx="2" fill="{p["soft"] if (r, c) != (2, 2) else p["main"]}"/>' for r in range(3) for c in range(3)))
    return frame(p, docs + calc + person(144, "#336666", larm=(-24, 124), rarm=(34, 96), tie=p["main"]) + coins(276, 4), plants=((20, 1.0),))


def insurance():  # 社会保険：盾と十字、保険料の箱に入るコイン
    p = PAL["insurance"]
    shield = (f'<path d="M222 40l36 13v28c0 23-16 39-36 45-20-6-36-22-36-45V53z" fill="{WHITE}" stroke="{p["deep"]}" stroke-width="3"/>'
              f'<rect x="216" y="62" width="12" height="36" rx="3" fill="{p["main"]}"/><rect x="204" y="74" width="36" height="12" rx="3" fill="{p["main"]}"/>')
    box = (f'<rect x="54" y="132" width="56" height="50" rx="6" fill="{p["soft"]}" stroke="{p["deep"]}" stroke-width="2.5"/>'
           f'<ellipse cx="82" cy="118" rx="10" ry="4" fill="#E8C468" stroke="#C9A445"/><ellipse cx="82" cy="102" rx="10" ry="4" fill="#E8C468" stroke="#C9A445"/>'
           f'<rect x="72" y="129" width="20" height="5" rx="2.5" fill="{p["deep"]}"/>')
    clip = (f'<rect x="166" y="104" width="26" height="34" rx="3" fill="{WHITE}" stroke="{p["deep"]}" stroke-width="2"/>'
            f'<path d="M171 116l3 3 6-6M171 128l3 3 6-6" stroke="{p["main"]}" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
    return frame(p, shield + box + person(146, p["main"], style="long", hair="#3A2A1A", larm=(-22, 124), rarm=(24, 116)) + clip)


def overtime():  # 残業・深夜：夜の窓（月と星）、時計、パソコン
    p = PAL["overtime"]
    win = (f'<rect x="186" y="34" width="96" height="72" rx="6" fill="#22407A"/>'
           f'<circle cx="256" cy="58" r="13" fill="#F2D27A"/><circle cx="262" cy="53" r="12" fill="#22407A"/>'
           + star(206, 52, 4, WHITE) + star(228, 76, 3, WHITE) + star(214, 92, 3.5, "#F2D27A")
           + f'<path d="M234 34V106M186 70H282" stroke="{p["soft"]}" stroke-width="3"/><rect x="186" y="34" width="96" height="72" rx="6" fill="none" stroke="{p["soft"]}" stroke-width="3"/>')
    clock = (f'<circle cx="70" cy="76" r="24" fill="{WHITE}" stroke="{p["main"]}" stroke-width="4"/>'
             f'<path d="M70 62V76L80 82" stroke="{p["deep"]}" stroke-width="3.5" fill="none" stroke-linecap="round"/>')
    desk = (f'<rect x="168" y="138" width="116" height="8" rx="3" fill="#8A97A8"/><rect x="176" y="146" width="6" height="38" fill="#8A97A8"/><rect x="270" y="146" width="6" height="38" fill="#8A97A8"/>'
            f'<rect x="208" y="112" width="46" height="28" rx="3" fill="{p["deep"]}"/><rect x="212" y="116" width="38" height="20" rx="2" fill="{p["soft"]}"/><rect x="200" y="138" width="62" height="4" rx="2" fill="#5D6B7D"/>'
            f'<path d="M180 138V116l14-10" stroke="#5D6B7D" stroke-width="3" fill="none"/><path d="M188 104l12 4-6 8z" fill="#F2D27A"/>')
    return frame(p, win + clock + desk + person(130, "#2B5C5C", larm=(-22, 124), rarm=(26, 120), face="think"), plants=((20, 1.0),))


def contract():  # 労働契約：2人と契約書・ペン
    p = PAL["contract"]
    doc = (f'<path d="M136 40H176L188 52V116H136Z" fill="{WHITE}" stroke="{LINE}" stroke-width="1.5"/>'
           f'<rect x="144" y="52" width="28" height="4" rx="2" fill="{p["main"]}"/>'
           + "".join(f'<rect x="144" y="{62 + i*9}" width="{36 - (i % 2)*10}" height="3.5" rx="1.75" fill="#DCD6E6"/>' for i in range(4))
           + f'<path d="M146 104q6-8 10 0t10 0" stroke="{p["deep"]}" stroke-width="2" fill="none"/><path d="M144 108H180" stroke="{LINE}" stroke-width="1.5"/>'
           f'<path d="M182 86l10-18 4 3-10 18-6 3z" fill="{p["main"]}"/>')
    badge = f'<circle cx="186" cy="118" r="12" fill="{p["main"]}"/><path d="M180 118l4 4 8-8" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/>'
    return frame(p, doc + badge + person(92, "#2B5C5C", larm=(-22, 124), rarm=(28, 112), tie=p["main"])
                 + person(232, p["main"], style="long", hair="#3A2A1A", larm=(-28, 112), rarm=(22, 124)), plants=((20, 1.0), (304, 0.9)))


def leaving():  # 退職：開いたドアと矢印、箱を持つ人
    p = PAL["leaving"]
    door = (f'<rect x="196" y="44" width="70" height="140" fill="#F7E9E3" stroke="{LINE}" stroke-width="2"/>'
            f'<path d="M196 44L236 56V178L196 184Z" fill="{p["main"]}"/><circle cx="228" cy="120" r="3" fill="{WHITE}"/>'
            f'<path d="M276 110h22m-8-8 8 8-8 8" stroke="{p["deep"]}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    cal = (f'<rect x="48" y="58" width="54" height="50" rx="6" fill="{WHITE}" stroke="{LINE}"/><rect x="48" y="58" width="54" height="12" rx="6" fill="{p["deep"]}"/>'
           f'<rect x="48" y="64" width="54" height="6" fill="{p["deep"]}"/><text x="75" y="99" font-size="20" font-weight="900" fill="{p["main"]}" text-anchor="middle" font-family="Arial">30</text>')
    boxp = person(146, "#336666", larm=(-14, 112), rarm=(14, 112))
    box = (f'<rect x="124" y="104" width="44" height="32" rx="3" fill="#D8B48A" stroke="#B48C60" stroke-width="1.5"/>'
           f'<path d="M124 112H168" stroke="#B48C60" stroke-width="1.5"/><rect x="132" y="94" width="10" height="12" fill="#8FB59C"/><rect x="146" y="96" width="14" height="10" rx="2" fill="{WHITE}" stroke="{LINE}"/>')
    return frame(p, door + cal + boxp + box, plants=((20, 1.0),))


def privacy():  # 個人データ：IDカード、鍵のかかったフォルダ、虫めがね
    p = PAL["privacy"]
    folder = (f'<path d="M186 58h30l8 8h44v68h-82z" fill="{p["soft"]}" stroke="{p["deep"]}" stroke-width="2"/>'
              f'<rect x="212" y="92" width="30" height="24" rx="4" fill="{p["main"]}"/><path d="M219 92v-7a8 8 0 0 1 16 0v7" stroke="{p["main"]}" stroke-width="4" fill="none"/>'
              f'<circle cx="227" cy="104" r="3.5" fill="{WHITE}"/>')
    card = (f'<rect x="46" y="96" width="64" height="42" rx="6" fill="{WHITE}" stroke="{p["deep"]}" stroke-width="2"/>'
            f'<circle cx="64" cy="114" r="8" fill="{p["soft"]}"/><circle cx="64" cy="111" r="4" fill="{p["main"]}"/><path d="M57 122q7-6 14 0" fill="{p["main"]}"/>'
            f'<rect x="78" y="106" width="24" height="4" rx="2" fill="{p["main"]}"/><rect x="78" y="114" width="18" height="3.5" rx="1.75" fill="#E2D3DA"/><rect x="78" y="121" width="22" height="3.5" rx="1.75" fill="#E2D3DA"/>')
    lens = f'<circle cx="182" cy="76" r="13" fill="#FFFFFFAA" stroke="{p["deep"]}" stroke-width="4"/><path d="M172 86l-9 9" stroke="{p["deep"]}" stroke-width="5" stroke-linecap="round"/>'
    return frame(p, folder + card + person(144, p["deep"], style="long", hair="#2B2B33", larm=(-22, 124), rarm=(24, 96)) + lens, plants=((20, 1.0), (304, 0.9)))


THUMBS = {"region": region, "holiday": holiday, "tax": tax, "insurance": insurance, "overtime": overtime,
          "contract": contract, "leaving": leaving, "privacy": privacy}

if __name__ == "__main__":
    for k, f in THUMBS.items():
        (OUT / f"guide-{k}.svg").write_text(f(), encoding="utf-8")
        print("guide-" + k + ".svg")
