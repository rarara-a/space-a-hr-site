"""用語集の図解（SVG）。用語のデータの "figure" から、ページの言語で描く。
型：flow（流れ）、compare（比べる）、levels（段階）、bar（割合）、chips（中身）、equation（式）
文字は ["日本語", "ベトナム語"]。図の中の言葉は承認の対象（用語のJSONに入っている）。"""
import html
import re
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from action_icons import ICONS  # noqa: E402  サイト共通のアイコン（96×96）

E = html.escape
W = 680
# 配色は「文字・背景・メイン」の3色＋どうしても区別が必要なときの1色（アクセント）だけ
# サイトのトンマナに合わせた色（site.css とアイコン素材の色）
INK, BG, TEAL, ACCENT = "#1E3F3A", "#FFFFFF", "#336666", "#E08A2E"
MUTE, LINE, TINT, GRAY = "#5B6E6A", "#E3ECEA", "#E4F4F1", "#9FD3D3"
TEAL2, ACCENT_T = "#279F9F", "#A8641B"  # 文字の補助・枠線・メインの薄い色
ORANGE = ACCENT
TEAL_L, ORANGE_L, CREAM = "card", "hl", "card"  # カードの種類（box() が色に直す）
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


def icon(name, x, y, size, color=None):
    """アイコンは雰囲気をそろえるため1色にする（白はそのまま）"""
    color = color or TEAL
    _bg, inner = ICONS.get(name, ICONS["list"])
    dark = "#8A4A12" if color == ACCENT else "#173B3B"
    light = "#F6D2AE" if color == ACCENT else "#B9D3D2"

    def tone(m):  # 明るい色→薄いメイン色、ふつう→メイン色、濃い色→濃いメイン色（形の区別は残す）
        h = m.group(0).lstrip("#")
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        if lum > 0.95:
            return "#FFFFFF"
        if lum > 0.78:
            return light
        if lum < 0.3:
            return dark
        return color
    inner = re.sub(r"#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b", tone, inner)
    bg = "#FCEFE2" if color == ACCENT else TINT
    sc = size / 96
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({sc:.4f})"><rect width="96" height="96" rx="48" fill="{bg}"/>{inner}</g>'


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
    if fill == "card":
        fill, stroke = "#FFFFFF", LINE
    elif fill == "hl":
        fill, stroke = "#FFFFFF", ACCENT
    s = f' stroke="{stroke}" stroke-width="{2 if stroke == ACCENT else 1.5}"' if stroke else ""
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
            pre = icon(name, x + w / 2 - sz / 2, y + 10, sz, ACCENT if head_color == ACCENT else TEAL)
            y, h = y + sz + 12, h - sz - 14
        else:
            pre = icon(name, x + 10, y + h / 2 - sz / 2, sz, ACCENT if head_color == ACCENT else TEAL)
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


def icon_in(name, cx, cy, size, circle):
    """塗った円の中に置く白いアイコン（明るい部分は円の色で抜く）"""
    _bg, inner = ICONS.get(name, ICONS["list"])

    def tone(m):
        h = m.group(0).lstrip("#")
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        if lum > 0.95:
            return circle
        if lum > 0.78:
            return "rgba(255,255,255,0.45)"
        return "#FFFFFF"
    inner = re.sub(r"#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b", tone, inner)
    sc = size / 96
    return f'<g transform="translate({cx - size / 2:.1f},{cy - size / 2:.1f}) scale({sc:.4f})">{inner}</g>'


def site_icon(name, x, y, size):
    """サイトの「会社がやること」と同じ色・形のアイコン（角の丸い四角）"""
    bg, inner = ICONS.get(name, ICONS["list"])
    sc = size / 96
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({sc:.4f})"><rect width="96" height="96" rx="28" fill="{bg}"/>{inner}</g>'


def disc(cx, cy, r, color, name):
    """図形の主役：サイトのアイコン。強調（結果・違い）はアクセント色の枠で示す"""
    out = site_icon(name, cx - r, cy - r, 2 * r)
    if color == ACCENT:
        out += f'<rect x="{cx - r - 5:.1f}" y="{cy - r - 5:.1f}" width="{2 * r + 10:.1f}" height="{2 * r + 10:.1f}" rx="{28 * r / 48 + 4:.1f}" fill="none" stroke="{ACCENT}" stroke-width="2.5"/>'
    return out


def chevron(cx, cy, s=9, color=GRAY):
    return f'<path d="M{cx - s * 0.55:.1f},{cy - s:.1f} L{cx + s * 0.6:.1f},{cy:.1f} L{cx - s * 0.55:.1f},{cy + s:.1f} Z" fill="{color}"/>'


def label_under(item, lang, cx, y, w, num=None, head_color=INK, fs=15, sfs=12.5):
    """図形の下に置く言葉：番号（アクセント色）→見出し→補足"""
    t = tx(item["t"], lang) if isinstance(item, dict) else tx(item, lang)
    sub = tx(item.get("s", ""), lang) if isinstance(item, dict) else ""
    out, yy = "", y
    if num:
        out += f'<text x="{cx:.0f}" y="{yy + 16:.0f}" text-anchor="middle" font-size="18" font-weight="800" fill="{ACCENT}" letter-spacing="1">{num}</text>'
        yy += 24
    tl = wrap(t, fs, w, lang)[:3]
    for i, l in enumerate(tl):
        out += f'<text x="{cx:.0f}" y="{yy + fs + i * fs * 1.3:.0f}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="{head_color}">{E(l)}</text>'
    yy += fs * 1.3 * len(tl) + 4
    if sub:
        sl = wrap(sub, sfs, w, lang)[:3]
        for i, l in enumerate(sl):
            out += f'<text x="{cx:.0f}" y="{yy + sfs + i * sfs * 1.35:.0f}" text-anchor="middle" font-size="{sfs}" fill="{MUTE}">{E(l)}</text>'
        yy += sfs * 1.35 * len(sl) + 2
    return out, yy


def label_right(item, lang, x, cy, w, num=None, head_color=INK, fs=15.5, sfs=12.5):
    t = tx(item["t"], lang) if isinstance(item, dict) else tx(item, lang)
    sub = tx(item.get("s", ""), lang) if isinstance(item, dict) else ""
    tl = wrap(t, fs, w, lang)[:3]
    sl = wrap(sub, sfs, w, lang)[:3] if sub else []
    nh = 20 if num else 0
    total = nh + len(tl) * fs * 1.3 + (len(sl) * sfs * 1.35 + 3 if sl else 0)
    y = cy - total / 2
    out = ""
    if num:
        out += f'<text x="{x:.0f}" y="{y + 15:.0f}" font-size="15" font-weight="800" fill="{ACCENT}">{num}</text>'
    y += nh
    for i, l in enumerate(tl):
        out += f'<text x="{x:.0f}" y="{y + fs * 0.95 + i * fs * 1.3:.0f}" font-size="{fs}" font-weight="700" fill="{head_color}">{E(l)}</text>'
    y += len(tl) * fs * 1.3 + 3
    for i, l in enumerate(sl):
        out += f'<text x="{x:.0f}" y="{y + sfs + i * sfs * 1.35:.0f}" font-size="{sfs}" fill="{MUTE}">{E(l)}</text>'
    return out


def heading(text, x, y):
    """左に縦棒のついた小見出し（参考の図解と同じ形）"""
    return (f'<rect x="{x}" y="{y - 15}" width="5" height="20" rx="2" fill="{TEAL2}"/>'
            f'<text x="{x + 13}" y="{y}" font-size="15.5" font-weight="800" fill="{INK}">{E(text)}</text>')


def render(fig, lang, narrow=False):
    W = 360 if narrow else 680
    typ, items = fig["type"], fig.get("items", [])
    parts, pad, H = [], 22, 200
    hl_last = fig.get("highlight_last", True)
    if typ in ("flow", "equation"):
        n = len(items)
        ops = fig.get("ops", ["+"] * (n - 1))
        if narrow:
            r, y = 28, 16
            for i, it in enumerate(items):
                last = i == n - 1
                col = ACCENT if (last and hl_last and typ == "equation") else TEAL
                cy = y + r
                parts.append(disc(pad + r, cy, r, col, icon_for(it)))
                num = f"{i + 1:02d}" if typ == "flow" else None
                parts.append(label_right(it, lang, pad + 2 * r + 16, cy, W - pad * 2 - 2 * r - 16, num, ACCENT_T if col == ACCENT else INK))
                y = cy + r
                if not last:
                    if typ == "equation":
                        parts.append(f'<text x="{pad + r:.0f}" y="{y + 24:.0f}" text-anchor="middle" font-size="22" font-weight="800" fill="{GRAY}">{E(ops[i])}</text>')
                    else:
                        parts.append(f'<path d="M{pad + r - 8},{y + 10} L{pad + r},{y + 20} L{pad + r + 8},{y + 10} Z" fill="{GRAY}"/>')
                    y += 30
            H = y + 10
        else:
            gap = 30
            cw = (W - 2 * pad - gap * (n - 1)) / n
            r = min(46, cw / 2 - 6)
            cy = 20 + r
            bottom = 0
            for i, it in enumerate(items):
                cx = pad + cw / 2 + i * (cw + gap)
                last = i == n - 1
                col = ACCENT if (last and hl_last and typ == "equation") else TEAL
                parts.append(disc(cx, cy, r, col, icon_for(it)))
                num = f"{i + 1:02d}" if typ == "flow" else None
                lab, yy = label_under(it, lang, cx, cy + r + 14, cw + 10, num, ACCENT_T if col == ACCENT else INK, 14.5 if n > 3 else 15.5)
                parts.append(lab)
                bottom = max(bottom, yy)
                if not last:
                    mx = cx + cw / 2 + gap / 2
                    if typ == "equation":
                        parts.append(f'<text x="{mx:.0f}" y="{cy + 9:.0f}" text-anchor="middle" font-size="26" font-weight="800" fill="{GRAY}">{E(ops[i])}</text>')
                    else:
                        parts.append(chevron(mx, cy))
                    if typ == "flow" and i < n - 1:
                        parts.append(f'<line x1="{mx:.0f}" y1="{cy + r + 14:.0f}" x2="{mx:.0f}" y2="{bottom - 6:.0f}" stroke="{LINE}" stroke-width="1.5"/>')
            H = bottom + 8
    elif typ == "compare":
        a, b = items[0], items[1]
        if narrow:
            r, y = 30, 14
            for i, it in enumerate((a, b)):
                col = TEAL if i == 0 else ACCENT
                cy = y + r
                parts.append(disc(pad + r, cy, r, col, icon_for({"t": it["t"], "h": it["h"], "s": it.get("s"), "i": it.get("i")})))
                lx = pad + 2 * r + 14
                lw = W - lx - pad
                parts.append(f'<text x="{lx}" y="{cy - 14}" font-size="13" font-weight="800" fill="{TEAL if col == TEAL else ACCENT_T}">{E(tx(it["h"], lang))}</text>')
                parts.append(label_right({"t": it["t"], "s": it.get("s", "")}, lang, lx, cy + 10, lw, None, INK, 15.5))
                y = cy + r + 8
                if i == 0:
                    parts.append(f'<line x1="{pad}" y1="{y + 10}" x2="{W - pad}" y2="{y + 10}" stroke="{GRAY}" stroke-width="2" stroke-dasharray="5 5"/>')
                    y += 22
            H = y + 6
        else:
            r, cy = 50, 70
            xs = (W * 0.27, W * 0.73)
            bottom = 0
            for i, it in enumerate((a, b)):
                col = TEAL if i == 0 else ACCENT
                parts.append(disc(xs[i], cy, r, col, icon_for({"t": it["t"], "h": it["h"], "s": it.get("s"), "i": it.get("i")})))
                head = f'<text x="{xs[i]:.0f}" y="{cy + r + 28:.0f}" text-anchor="middle" font-size="14" font-weight="800" fill="{TEAL if col == TEAL else ACCENT_T}">{E(tx(it["h"], lang))}</text>'
                lab, yy = label_under({"t": it["t"], "s": it.get("s", "")}, lang, xs[i], cy + r + 34, W * 0.42, None, INK, 16)
                parts.append(head + lab)
                bottom = max(bottom, yy)
            parts.append(f'<line x1="{W / 2}" y1="16" x2="{W / 2}" y2="{bottom:.0f}" stroke="{GRAY}" stroke-width="2" stroke-dasharray="6 6"/>')
            ax1, ax2 = xs[0] + r + 14, xs[1] - r - 14
            parts.append(f'<line x1="{ax1 + 8:.0f}" y1="{cy}" x2="{ax2 - 8:.0f}" y2="{cy}" stroke="{TEAL2}" stroke-width="2.5"/>'
                         f'<path d="M{ax1 + 12:.0f},{cy - 7} L{ax1:.0f},{cy} L{ax1 + 12:.0f},{cy + 7}" fill="none" stroke="{TEAL2}" stroke-width="2.5" stroke-linejoin="round"/>'
                         f'<path d="M{ax2 - 12:.0f},{cy - 7} L{ax2:.0f},{cy} L{ax2 - 12:.0f},{cy + 7}" fill="none" stroke="{TEAL2}" stroke-width="2.5" stroke-linejoin="round"/>')
            H = bottom + 8
    elif typ == "levels":
        n = len(items)
        rh, gapv = (50 if narrow else 44), 8
        y0 = 14
        tints = ["#336666", "#279F9F", "#9FD3D3", "#E4F4F1"]
        for i, it in enumerate(items):
            frac = 1 - i * ((0.18 if narrow else 0.36) / max(n - 1, 1)) if fig.get("pyramid", True) else 1
            w = (W - 2 * pad) * frac
            x = (W - w) / 2
            y = y0 + i * (rh + gapv)
            col = tints[min(i, 3)] if n <= 4 else tints[min(i * 3 // (n - 1), 3)]
            tc = "#FFFFFF" if i < 2 else INK
            parts.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{rh}" rx="6" fill="{col}"/>')
            parts.append(site_icon(icon_for(it), x + 6, y + 5, rh - 10))
            label = tx(it["t"] if isinstance(it, dict) else it, lang)
            sub = tx(it.get("s", ""), lang) if isinstance(it, dict) else ""
            cx = x + 44 + (w - 52) / 2
            line = label + ("　" + sub if sub and lang == "ja" else ("  ·  " + sub if sub else ""))
            if width(line, 14.5, lang) > w - 60 and sub:
                parts.append(text_block([label, sub], cx, y + rh / 2, 13, tc, 700, 1.25))
            else:
                parts.append(text_block([line], cx, y + rh / 2, 14.5 if width(line, 14.5, lang) <= w - 60 else 12.5, tc, 700))
        H = y0 + n * (rh + gapv) + 4
    elif typ == "bar":
        y = 14
        if fig.get("title"):
            parts.append(heading(tx(fig["title"], lang), pad, y + 16))
            y += 32
        tot = sum(it["v"] for it in items)
        x, bw = pad, W - 2 * pad
        cols = [TEAL, "#9FD3D3", "#E4F4F1", ACCENT]
        for i, it in enumerate(items):
            w = bw * it["v"] / tot
            segc = it.get("c", cols[i % 4])
            parts.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="56" fill="{segc}"/>')
            lab = tx(it["t"], lang)
            light = segc in ("#9FD3D3", "#E4F4F1", "#E3ECEA")
            if min(width(wd, 14, lang) for wd in (lab.split(" ") if lang == "vi" else [lab[:2]])) <= w - 8:
                parts.append(text_block(wrap(lab, 14, w - 12, lang)[:2], x + w / 2, y + 28, 14, INK if light else "#fff", 700))
            if it.get("s"):
                parts.append(text_block(wrap(tx(it["s"], lang), 12.5, max(w, 110) - 8, lang)[:2], x + w / 2, y + 78, 12.5, MUTE, 500))
            x += w
        H = y + 100
    elif typ == "chips":
        n = len(items)
        per = min(n, 2 if narrow else 4)
        rows = (n + per - 1) // per
        y = 12
        if fig.get("title"):
            parts.append(heading(tx(fig["title"], lang), pad, y + 16))
            y += 34
        cw = (W - 2 * pad) / per
        r = 28 if narrow else 30
        rowh = 2 * r + (48 if narrow else 58)
        for i, it in enumerate(items):
            rr, c = divmod(i, per)
            cx = pad + cw / 2 + c * cw
            cy = y + r + rr * rowh
            parts.append(site_icon(icon_for(it), cx - r, cy - r, 2 * r))
            lab, _ = label_under(it, lang, cx, cy + r + 4, cw - 10, None, INK, 14)
            parts.append(lab)
        H = y + rows * rowh - 6
    note = fig.get("note")
    if note:
        nl = wrap(tx(note, lang), 12.5, W - 2 * pad, lang)
        parts.append(f'<line x1="{pad}" y1="{H + 4:.0f}" x2="{W - pad}" y2="{H + 4:.0f}" stroke="{LINE}" stroke-width="1"/>')
        for i, l in enumerate(nl):
            parts.append(f'<text x="{W / 2:.0f}" y="{H + 24 + i * 17:.0f}" text-anchor="middle" font-size="12.5" fill="{MUTE}">{E(l)}</text>')
        H += 18 + len(nl) * 17
    alt = tx(fig.get("alt", ""), lang)
    FH = max(H + 16, W * 0.42) if not narrow else H + 16  # PCは高さの下限をそろえ、中身を上下の真ん中に置く
    dy = (FH - H) / 2
    return (f'<svg class="gl-fig {"mob" if narrow else "desk"}" viewBox="0 0 {W} {FH:.0f}" role="img" aria-label="{E(alt)}" xmlns="http://www.w3.org/2000/svg" '
            f'style="font-family:{FONT}"><g transform="translate(0,{dy:.1f})">' + "".join(parts) + "</g></svg>")
