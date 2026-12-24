"""用語集の図解（SVG）。用語のデータの "figure" から、ページの言語で描く。
型：flow（流れ）、compare（比べる）、levels（段階）、bar（割合）、chips（中身）、equation（式）
文字は ["日本語", "ベトナム語"]。図の中の言葉は承認の対象（用語のJSONに入っている）。"""
import html

E = html.escape
W = 680
TEAL, TEAL_L, ORANGE, ORANGE_L, INK, MUTE, CREAM = "#336666", "#E3F1F1", "#D9822B", "#FBEBD8", "#1F3333", "#5B6B6B", "#F7F1E8"
FONT = "'Noto Sans JP','Be Vietnam Pro',sans-serif"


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


def card_text(item, lang, x, y, w, h, fill, head_color=INK, fs=16, sfs=12.5):
    """item: [ja, vi] か {"t": [..], "s": [..]}"""
    if isinstance(item, dict):
        t, s = tx(item["t"], lang), tx(item.get("s", ""), lang)
    else:
        t, s = tx(item, lang), ""
    tl = wrap(t, fs, w - 20, lang)
    sl = wrap(s, sfs, w - 20, lang) if s else []
    total = len(tl) * fs * 1.3 + (len(sl) * sfs * 1.35 + 6 if sl else 0)
    top = y + h / 2 - total / 2
    out = text_block(tl, x + w / 2, top + len(tl) * fs * 1.3 / 2, fs, head_color, 700, 1.3)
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
                parts.append(card_text({"t": it["t"], "s": it.get("s", "")}, lang, pad, y + 36, W - 2 * pad, 76, fill, col, 16, 13.5))
                y += 112 + 14
                continue
            fill = ORANGE_L if (last and fig.get("highlight_last", True)) else TEAL_L
            parts.append(box(pad, y, W - 2 * pad, 64, fill))
            parts.append(card_text(it, lang, pad, y, W - 2 * pad, 64, fill, ORANGE if fill == ORANGE_L else TEAL, 16, 13))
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
        H = 170
        for i, it in enumerate(items):
            x = pad + i * (bw + gap)
            last = i == n - 1
            fill = ORANGE_L if (last and fig.get("highlight_last", True)) else TEAL_L
            parts.append(box(x, 30, bw, 110, fill))
            parts.append(card_text(it, lang, x, 30, bw, 110, fill, ORANGE if fill == ORANGE_L else TEAL, 15.5 if n <= 3 else 14.5))
            if not last:
                if typ == "equation":
                    ops = fig.get("ops", ["+"] * (n - 1))
                    parts.append(f'<text x="{x + bw + gap / 2:.0f}" y="{91}" text-anchor="middle" font-size="24" font-weight="800" fill="{TEAL}">{E(ops[i])}</text>')
                else:
                    parts.append(arrow(x + bw + 6, 85, x + bw + gap - 4))
    elif typ == "compare":
        bw = (W - 2 * pad - 24) / 2
        H = 200
        for i, it in enumerate(items[:2]):
            x = pad + i * (bw + 24)
            fill = TEAL_L if i == 0 else ORANGE_L
            col = TEAL if i == 0 else ORANGE
            parts.append(box(x, 24, bw, 150, fill))
            head = tx(it["h"], lang)
            parts.append(box(x, 24, bw, 40, col))
            parts.append(text_block(wrap(head, 15, bw - 20, lang)[:1], x + bw / 2, 44, 15, "#fff", 700))
            parts.append(card_text({"t": it["t"], "s": it.get("s", "")}, lang, x, 64, bw, 110, fill, col, 15, 12.5))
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
            label = tx(it["t"] if isinstance(it, dict) else it, lang)
            sub = tx(it.get("s", ""), lang) if isinstance(it, dict) else ""
            line = label + ("　" + sub if sub and lang == "ja" else ("  ·  " + sub if sub else ""))
            if narrow and width(line, 14.5, lang) > w - 16 and sub:
                parts.append(text_block([label, sub], W / 2, y + rh / 2, 13, col, 700, 1.25))
            else:
                parts.append(text_block([line], W / 2, y + rh / 2, 14.5, col, 700))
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
            parts.append(text_block([tx(fig["title"], lang)], W / 2, 30, 14, TEAL, 700))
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
            parts.append(card_text(it, lang, x, y, bw, 62, TEAL_L, TEAL, 14.5, 12))
    note = fig.get("note")
    if note:
        nl = wrap(tx(note, lang), 13, W - 30, lang)
        parts.append(text_block(nl, W / 2, H + 4 + len(nl) * 9, 13, MUTE, 500))
        H += 14 + len(nl) * 18
    alt = tx(fig.get("alt", ""), lang)
    return (f'<svg class="gl-fig {"mob" if narrow else "desk"}" viewBox="0 0 {W} {H:.0f}" role="img" aria-label="{E(alt)}" xmlns="http://www.w3.org/2000/svg" '
            f'style="font-family:{FONT}">' + "".join(parts) + "</svg>")
