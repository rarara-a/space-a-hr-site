"""用語集の図解（SVG）。用語のデータの "figure" から、ページの言語で描く。
型：flow（流れ）、compare（比べる）、levels（段階）、bar（割合）、chips（中身）、equation（式）
文字は ["日本語", "ベトナム語"]。図の中の言葉は承認の対象（用語のJSONに入っている）。"""
import html
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from action_icons import ICONS  # noqa: E402  サイト共通のアイコン（96×96）

E = html.escape
W = 680
TEAL, TEAL_L, ORANGE, ORANGE_L, INK, MUTE, CREAM = "#336666", "#E3F1F1", "#D9822B", "#FBEBD8", "#1F3333", "#5B6B6B", "#F7F1E8"
FONT = "'Noto Sans JP','Be Vietnam Pro',sans-serif"


# 言葉（日本語）からアイコンを選ぶ。上から順に見て、最初に当てはまったもの。図の "i" で個別に指定もできる
ICON_RULES = [
    ("training", "研修"), ("hospital", "病気 けが 出産 妊娠 健康 手当て 救助 診断"), ("alarm", "施行日 期限"),
    ("alert", "違反 罰 遅納 事故 過ぎる 低い"), ("lock", "個人データ センシティブ 名前 住所 電話 身分証"),
    ("sign", "署名 サイン はんこ 同意 OK 合意 協約"), ("globe", "外国人 ビザ 滞在 プラットフォーム オンライン VNeID 電子 スマホ"),
    ("person-check", "本人確認 承認 許可 免除 確かめる 本採用 働ける"), ("search", "調査 説明 理由"),
    ("send", "送る 出す 発行 通報 申請 受け取る 届け 報告"), ("megaphone", "知らせる 公布"),
    ("refresh", "置き換え 振替 経過 移る 古い 新しい 次の"), ("percent", "% 税率 料率 控除"),
    ("calc", "計算 合計 精算 算定"), ("coin-up", "上乗せ 上限 高い 増える 多い"),
    ("money", "給与 給料 所得 手当 賃金 ドン 保険料 組合費 税金 個人所得税 払う 総額 基本給"),
    ("shield", "保険 安全 保護具 守"), ("clock", "時間 夜 残業 時 予告"), ("sun", "昼 休 祝日 年12日 年13日"),
    ("calendar", "月 年 日 期間 時期 ふだん"), ("people", "従業員 組合 代表 話し合 家族 子ども 親 配偶者 国会 委員会 会社 人"),
    ("doc", "書類 申告 契約 法令 法律 政令 通達 決議 ルール 規則 規律 証明書 内容"),
]


def icon_for(item, lang_text=""):
    if isinstance(item, dict) and item.get("i"):
        return item["i"]
    words = []
    for k in ("t", "h", "s"):
        v = item.get(k) if isinstance(item, dict) else (item if k == "t" else None)
        if v:
            words.append(v if isinstance(v, str) else v[0])
    text = " ".join(words)
    for name, kws in ICON_RULES:
        if any(k in text for k in kws.split()):
            return name
    return "list"


def icon(name, x, y, size):
    bg, inner = ICONS.get(name, ICONS["list"])
    sc = size / 96
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({sc:.4f})"><rect width="96" height="96" rx="28" fill="{bg}"/>{inner}</g>'


def tx(v, lang):
    if isinstance(v, str):
        return v
    return v[0] if lang == "ja" else (v[1] if len(v) > 1 else v[0])


def width(s, fs, lang):
    w = 0
    for ch in s:
        w += fs if ord(ch) > 0x2E80 else fs * (0.58 if lang == "vi" else 0.56)
    return w


def wrap(s, fs, maxw, lang):
    if lang == "vi" or all(ord(c) < 0x2E80 for c in s):
        out, cur = [], ""
        for wd in s.split(" "):
            t = (cur + " " + wd).strip()
            if width(t, fs, lang) > maxw and cur:
                out.append(cur); cur = wd
            else:
                cur = t
        return out + ([cur] if cur else [])
    out, cur = [], ""
    for ch in s:
        if width(cur + ch, fs, lang) > maxw and cur and ch not in "、。）」・":
            out.append(cur); cur = ch
        else:
            cur += ch
    out = out + ([cur] if cur else [])
    if len(out) > 1 and len(out[-1]) <= 2 and len(out[-2]) > 3:  # 1〜2文字だけの行を作らない
        k = 3 - len(out[-1])
        out[-1] = out[-2][-k:] + out[-1]
        out[-2] = out[-2][:-k]
    return out


def text_block(lines, cx, cy, fs, color=INK, weight=500, lh=1.35):
    n = len(lines)
    y0 = cy - (n - 1) * fs * lh / 2 + fs * 0.35
    return "".join(f'<text x="{cx:.0f}" y="{y0 + i * fs * lh:.0f}" text-anchor="middle" font-size="{fs}" font-weight="{weight}" fill="{color}">{E(l)}</text>'
                   for i, l in enumerate(lines))


def box(x, y, w, h, fill, stroke=None, r=12):
    s = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ""
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{r}" fill="{fill}"{s}/>'


def arrow(x1, y, x2, color=TEAL):
    return (f'<line x1="{x1:.0f}" y1="{y:.0f}" x2="{x2 - 7:.0f}" y2="{y:.0f}" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<path d="M{x2 - 9:.0f},{y - 6:.0f} L{x2:.0f},{y:.0f} L{x2 - 9:.0f},{y + 6:.0f}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')


def card_text(item, lang, x, y, w, h, fill, head_color=INK, fs=16, sfs=12.5, ic=None):
    """item: [ja, vi] か {"t": [..], "s": [..]}。ic=("top"|"left", size) でアイコンを付ける"""
    pre = ""
    if ic:
        where, sz = ic
        name = icon_for(item)
        if where == "top":
            pre = icon(name, x + w / 2 - sz / 2, y + 10, sz)
            y, h = y + sz + 12, h - sz - 14
        else:
            pre = icon(name, x + 10, y + h / 2 - sz / 2, sz)
            x, w = x + sz + 12, w - sz - 18
    if isinstance(item, dict):
        t, s = tx(item["t"], lang), tx(item.get("s", ""), lang)
    else:
        t, s = tx(item, lang), ""
    tl = wrap(t, fs, w - 20, lang)
    sl = wrap(s, sfs, w - 20, lang) if s else []
    total = len(tl) * fs * 1.3 + (len(sl) * sfs * 1.35 + 6 if sl else 0)
    top = y + h / 2 - total / 2
    out = pre + text_block(tl, x + w / 2, top + len(tl) * fs * 1.3 / 2, fs, head_color, 700, 1.3)
    if sl:
        out += text_block(sl, x + w / 2, top + len(tl) * fs * 1.3 + 6 + len(sl) * sfs * 1.35 / 2, sfs, MUTE, 400)
    return out


def render(fig, lang, narrow=False):
    W = 360 if narrow else 680
    typ, items = fig["type"], fig.get("items", [])
    parts, H = [], 220
    pad = 20
    if narrow and typ in ("flow", "equation", "compare"):
        seq = items if typ != "compare" else items[:2]
        y = 14
        for i, it in enumerate(seq):
            last = i == len(seq) - 1
            if typ == "compare":
                fill, col = (TEAL_L, TEAL) if i == 0 else (ORANGE_L, ORANGE)
                parts.append(box(pad, y, W - 2 * pad, 112, fill))
                parts.append(box(pad, y, W - 2 * pad, 36, col))
                parts.append(text_block([tx(it["h"], lang)], W / 2, y + 18, 15, "#fff", 700))
                parts.append(card_text({"t": it["t"], "s": it.get("s", ""), "h": it["h"], "i": it.get("i")}, lang, pad, y + 36, W - 2 * pad, 76, fill, col, 16, 13.5, ("left", 44)))
                y += 112 + 14
                continue
            fill = ORANGE_L if (last and fig.get("highlight_last", True)) else TEAL_L
            parts.append(box(pad, y, W - 2 * pad, 64, fill))
            parts.append(card_text(it, lang, pad, y, W - 2 * pad, 64, fill, ORANGE if fill == ORANGE_L else TEAL, 16, 13, ("left", 40)))
            y += 64
            if not last:
                if typ == "equation":
                    ops = fig.get("ops", ["+"] * (len(seq) - 1))
                    parts.append(f'<text x="{W / 2:.0f}" y="{y + 23:.0f}" text-anchor="middle" font-size="22" font-weight="800" fill="{TEAL}">{E(ops[i])}</text>')
                else:
                    parts.append(f'<path d="M{W / 2 - 8:.0f},{y + 9:.0f} L{W / 2:.0f},{y + 21:.0f} L{W / 2 + 8:.0f},{y + 9:.0f}" fill="none" stroke="{TEAL}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
                y += 30
        H = y + 6
    elif typ in ("flow", "equation"):
        n = len(items)
        gap = 34
        bw = (W - 2 * pad - gap * (n - 1)) / n
        H = 200
        for i, it in enumerate(items):
            x = pad + i * (bw + gap)
            last = i == n - 1
            fill = ORANGE_L if (last and fig.get("highlight_last", True)) else TEAL_L
            parts.append(box(x, 24, bw, 150, fill))
            parts.append(card_text(it, lang, x, 24, bw, 150, fill, ORANGE if fill == ORANGE_L else TEAL, 15.5 if n <= 3 else 14.5, 12.5, ("top", 44)))
            if not last:
                if typ == "equation":
                    ops = fig.get("ops", ["+"] * (n - 1))
                    parts.append(f'<text x="{x + bw + gap / 2:.0f}" y="{107}" text-anchor="middle" font-size="24" font-weight="800" fill="{TEAL}">{E(ops[i])}</text>')
                else:
                    parts.append(arrow(x + bw + 6, 99, x + bw + gap - 4))
    elif typ == "compare":
        bw = (W - 2 * pad - 24) / 2
        H = 236
        for i, it in enumerate(items[:2]):
            x = pad + i * (bw + 24)
            fill = TEAL_L if i == 0 else ORANGE_L
            col = TEAL if i == 0 else ORANGE
            parts.append(box(x, 24, bw, 186, fill))
            head = tx(it["h"], lang)
            parts.append(box(x, 24, bw, 40, col))
            parts.append(text_block(wrap(head, 15, bw - 20, lang)[:1], x + bw / 2, 44, 15, "#fff", 700))
            parts.append(card_text({"t": it["t"], "s": it.get("s", ""), "h": it["h"], "i": it.get("i")}, lang, x, 64, bw, 146, fill, col, 15, 12.5, ("top", 48)))
        parts.append(f'<text x="{W / 2:.0f}" y="104" text-anchor="middle" font-size="15" font-weight="800" fill="{MUTE}">{E(tx(fig.get("vs", ["と", "và"]), lang))}</text>' if fig.get("vs") else "")
    elif typ == "levels":
        n = len(items)
        rh = 46 if narrow else 40
        H = 30 + n * (rh + 8) + 10
        for i, it in enumerate(items):
            frac = 1 - i * ((0.28 if narrow else 0.5) / max(n - 1, 1)) if fig.get("pyramid", True) else 1
            w = (W - 2 * pad - (0 if narrow else 200)) * frac + (0 if narrow else 200)
            x = (W - w) / 2
            fill = TEAL if i == 0 else (TEAL_L if i < n - 1 else CREAM)
            col = "#fff" if i == 0 else INK
            y = 24 + i * (rh + 8)
            parts.append(box(x, y, w, rh, fill, None, 10))
            parts.append(icon(icon_for(it), x + 6, y + 5, rh - 10))
            label = tx(it["t"] if isinstance(it, dict) else it, lang)
            sub = tx(it.get("s", ""), lang) if isinstance(it, dict) else ""
            line = label + ("　" + sub if sub and lang == "ja" else ("  ·  " + sub if sub else ""))
            cx = x + rh - 4 + (w - rh + 4) / 2  # アイコンの右の残りの真ん中
            if width(line, 14.5, lang) > w - rh - 10 and sub:
                parts.append(text_block([label, sub], cx, y + rh / 2, 13, col, 700, 1.25))
            else:
                parts.append(text_block([line], cx, y + rh / 2, 14.5 if width(line, 14.5, lang) <= w - rh - 10 else 12.5, col, 700))
    elif typ == "bar":
        H = 170
        tot = sum(it["v"] for it in items)
        x = pad
        bw = W - 2 * pad
        cols = [TEAL, ORANGE, "#8FBFBF", "#E9B57E"]
        for i, it in enumerate(items):
            w = bw * it["v"] / tot
            parts.append(f'<rect x="{x:.0f}" y="50" width="{w:.0f}" height="54" fill="{it.get("c", cols[i % 4])}"/>')
            lab = tx(it["t"], lang)
            if min(width(wd, 14, lang) for wd in (lab.split(" ") if lang == "vi" else [lab[:2]])) <= w - 8:
                parts.append(text_block(wrap(lab, 14, w - 12, lang)[:2], x + w / 2, 77, 14, "#fff", 700))
            if it.get("s"):
                parts.append(text_block(wrap(tx(it["s"], lang), 12.5, max(w, 120) - 8, lang)[:2], x + w / 2, 128, 12.5, MUTE, 500))
            x += w
        parts.insert(0, f'<rect x="{pad}" y="50" width="{bw}" height="54" rx="10" fill="#eee"/>')
        if fig.get("title"):
            ttl = tx(fig["title"], lang)
            tw = width(ttl, 14, lang)
            parts.append(icon(icon_for({"t": fig["title"], "i": fig.get("i")}), max(pad, W / 2 - tw / 2 - 34), 14, 28))
            parts.append(text_block([ttl], max(W / 2, pad + 34 + tw / 2 + 4), 30, 14, TEAL, 700))
    elif typ == "chips":
        n = len(items)
        per = min(n, 2 if narrow else 4)
        rows = (n + per - 1) // per
        bw = (W - 2 * pad - 14 * (per - 1)) / per
        H = 70 + rows * 76
        if fig.get("title"):
            parts.append(box(pad, 18, W - 2 * pad, 40, TEAL, None, 10))
            parts.append(text_block([tx(fig["title"], lang)], W / 2, 38, 15.5, "#fff", 700))
        for i, it in enumerate(items):
            r, c = divmod(i, per)
            x = pad + c * (bw + 14)
            y = 72 + r * 76
            parts.append(box(x, y, bw, 62, TEAL_L, None, 12))
            parts.append(card_text(it, lang, x, y, bw, 62, TEAL_L, TEAL, 14.5, 12, ("left", 38)))
    note = fig.get("note")
    if note:
        nl = wrap(tx(note, lang), 13, W - 30, lang)
        parts.append(text_block(nl, W / 2, H + 4 + len(nl) * 9, 13, MUTE, 500))
        H += 14 + len(nl) * 18
    alt = tx(fig.get("alt", ""), lang)
    return (f'<svg class="gl-fig {"mob" if narrow else "desk"}" viewBox="0 0 {W} {H:.0f}" role="img" aria-label="{E(alt)}" xmlns="http://www.w3.org/2000/svg" '
            f'style="font-family:{FONT}">' + "".join(parts) + "</svg>")
