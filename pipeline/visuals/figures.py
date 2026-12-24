"""承認済みの記事から、日越の図解画像を作る（TODO 1A-12）

使い方:
  python3 pipeline/visuals/figures.py                 承認済みの記事すべて
  python3 pipeline/visuals/figures.py L-001 L-008     指定した記事だけ
  python3 pipeline/visuals/figures.py --draft 下書き.json --social SNS.json --out 出力フォルダ   （確認用）

できるもの（1記事・1言語ごと）
  site/assets/figures/<ID>-<ja|vi>-square.png   1080×1080（Facebook・Zalo・記事の中）
  site/assets/figures/<ID>-<ja|vi>-wide.png     1200×630（リンクを貼ったときの画像・記事の見出し）

決まり
- 数字・日付は記事データ（content/articles・content/social）からだけ入れる。ここで文を作らない。
- 記事ごとにAIで絵を作らない。絵は illust.py の素材セットを組み合わせるだけ。
- どの画像にも「サイト名・根拠の文書番号・確認日・法的助言ではありません」を入れる。
- 枠に収まらないときは画像を作らずに止まる（文字を小さくしてごまかさない）。確認画面で文を短くしてもらう。

テンプレート（figure.type で選ぶ）
  金額表 … いちばん上の行を大きく見せ、全体を小さな表で
  比較   … 変更前 → 変更後 を行ごとに並べる（列は 項目・変更前・変更後 の3つ）
  ポイント … 変更点を「項目：中身」で並べる（列は 項目・中身 の2つ。変更前の値がないとき用）
  その他 … 会社がやること（チェックリスト）
  ※ 期限カード・手順の流れ・ひとことで言うと は次の版で足す

画像にするのは Playwright（Chromium）。フォントは Noto Sans CJK JP と Inter（ベトナム語）を使う。
"""
import argparse, html, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import illust as I  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
ART = ROOT / "content" / "articles"
SOC = ROOT / "content" / "social"
OUT = ROOT / "site" / "assets" / "figures"
E = html.escape

TXT = {
    "ja": {"series": "ひとことで言うと", "todo": "会社がやること", "basis": "根拠", "checked": "確認日",
           "legal": "法的助言ではありません", "who": "ポイント", "before": "変更前", "after": "変更後"},
    "vi": {"series": "Nói ngắn gọn", "todo": "Việc công ty cần làm", "basis": "Căn cứ", "checked": "Kiểm tra",
           "legal": "Không phải tư vấn pháp lý", "who": "Điểm chính", "before": "Trước", "after": "Sau"},
}
IMPACT_VI = {"対応必須": "Bắt buộc xử lý", "要確認": "Cần kiểm tra", "参考": "Tham khảo"}

CSS = """
*{box-sizing:border-box;margin:0}
body{width:%(w)dpx;height:%(h)dpx;overflow:hidden;background:#FBFCFC;color:#1A2222;
 font-family:%(font)s}
.f{width:%(w)dpx;height:%(h)dpx;display:flex;flex-direction:column}
.hd{background:#1E3F3A;color:#fff;padding:%(hp)s;display:flex;align-items:center;gap:24px}
.hd .t{flex:1;min-width:0}
.hd small{display:block;color:#9FD3CB;font-weight:700;font-size:%(sm)dpx;letter-spacing:.02em}
.hd b{display:block;font-weight:900;font-size:%(hb)dpx;line-height:1.25;margin-top:6px}
.bd{flex:1;padding:%(bp)s;display:flex;flex-direction:column;gap:%(gap)dpx;min-height:0}
.row{display:flex;gap:28px;align-items:center}
.card{background:#fff;border:5px solid #E8A65D;border-radius:28px;padding:18px 30px;flex:1}
.card .l{font-size:28px;font-weight:700;color:#5A6B6B}
.card .old{font-size:38px;font-weight:700;color:#9AA7A7;text-decoration:line-through;margin-top:4px}
.card .new{font-size:56px;font-weight:900;color:#B3402A;line-height:1.1}
.card .d{font-size:28px;font-weight:900;color:#B3402A}
table{border-collapse:collapse;width:100%%;font-size:%(tf)dpx}
th,td{text-align:left;padding:8px 12px;border-bottom:2px solid #E1E9E9;vertical-align:top}
th{color:#5A6B6B;font-size:%(th)dpx;font-weight:700}
td:first-child{white-space:nowrap;font-weight:700}
td.hl{color:#B3402A;font-weight:900}
.cmp{display:flex;flex-direction:column;gap:16px}
.ci{display:grid;grid-template-columns:%(cc)s;gap:14px;align-items:stretch}
.ci .k{font-size:%(ck)dpx;font-weight:900;color:#1E3F3A;align-self:center}
.ci .a,.ci .b{border-radius:18px;padding:14px 18px;font-size:%(cv)dpx;line-height:1.35}
.ci .a{background:#EEF2F2;color:#5A6B6B}
.ci .b{background:#FFF1EC;color:#8A3A22;font-weight:900;border:3px solid #E9B3A2}
.ci .ar{align-self:center;font-size:34px;color:#B3402A;font-weight:900}
.pts{display:flex;flex-direction:column;gap:12px}
.pi{display:grid;grid-template-columns:38%% 1fr;gap:14px;align-items:stretch}
.pi .k{font-size:%(ck)dpx;font-weight:900;color:#1E3F3A;align-self:center;line-height:1.3}
.pi .v{background:#FFF1EC;color:#8A3A22;font-weight:900;border:3px solid #E9B3A2;border-radius:18px;padding:12px 18px;font-size:%(cv)dpx;line-height:1.35}
.cap{font-size:%(ct)dpx;font-weight:900;color:#1E3F3A}
ul{list-style:none;padding:0;display:flex;flex-direction:column;gap:12px}
li{background:#fff;border:3px solid #DDE6E6;border-radius:18px;padding:14px 18px 14px 70px;position:relative;font-size:%(li)dpx;line-height:1.35}
li:before{content:"";position:absolute;left:22px;top:50%%;margin-top:-16px;width:26px;height:26px;border:4px solid #279F9F;border-radius:8px}
.ft{background:#F2F6F6;padding:%(fp)s;font-size:%(ff)dpx;color:#5A6B6B;display:flex;gap:18px;flex-wrap:wrap;align-items:baseline}
.ft b{color:#1E3F3A;font-size:%(fb)dpx}
svg{display:block}
"""

SIZES = {
    "square": dict(w=1080, h=1080, hp="34px 56px", sm=26, hb=46, bp="28px 56px", gap=20, tf=27, th=22, cc="200px 1fr 44px 1fr",
                   ck=27, cv=27, ct=30, li=28, fp="22px 56px", ff=20, fb=24),
    "wide": dict(w=1200, h=630, hp="26px 48px", sm=22, hb=40, bp="22px 48px", gap=16, tf=22, th=18, cc="180px 1fr 40px 1fr",
                 ck=22, cv=22, ct=24, li=23, fp="14px 48px", ff=17, fb=20),
}


def svg(inner, w, h):
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-hidden="true">{inner}</svg>'


def head_icon(art):
    t = (art.get("figure") or {}).get("type", "")
    if t == "金額表":
        return svg(I.env(60, 60, 1.25), 120, 120)
    if t == "比較":
        return svg(I.warn(60, 64, 1.3), 120, 120)
    return svg(I.doc(60, 60, 1.2), 120, 120)


def fig_rows(art, soc, lang):
    fig = (soc.get("figure_vi") if lang == "vi" else art.get("figure")) or {}
    return fig.get("type") or (art.get("figure") or {}).get("type", ""), fig.get("rows") or []


def body_amount(art, soc, lang, size):
    _, rows = fig_rows(art, soc, lang)
    hdr, data = rows[0], rows[1:]
    top = data[0]
    parts = []
    if size == "square":
        pic = svg(I.hr(100, 50, 1.4, face="wow"), 200, 220)
        card = (f'<div class="card"><div class="l">{E(top[0])} ／ {E(hdr[-2])}</div>'
                f'<div class="old">{E(top[-3]) if len(top) >= 4 else ""}</div><div class="new">{E(top[-2])}</div>'
                f'<div class="d">{E(top[-1])}</div></div>')
        parts.append(f'<div class="row">{pic}{card}</div>')
    keep = lambda r: [r[0]] + r[-2:]
    rest = data[1:] if size == "square" else data  # 正方形では、いちばん上の行はカードで見せたので表から外す
    trs = "".join("<tr>" + "".join(f'<td{" class=\"hl\"" if j == 2 else ""}>{E(c)}</td>' for j, c in enumerate(keep(r))) + "</tr>" for r in rest)
    parts.append(f'<table><thead><tr>{"".join(f"<th>{E(c)}</th>" for c in keep(hdr))}</tr></thead><tbody>{trs}</tbody></table>')
    return "".join(parts)


def body_compare(art, soc, lang, size):
    _, rows = fig_rows(art, soc, lang)
    hdr, data = rows[0], rows[1:]
    items = "".join(f'<div class="ci"><div class="k">{E(r[0])}</div><div class="a">{E(r[1])}</div><div class="ar">→</div><div class="b">{E(r[2])}</div></div>' for r in data)
    heads = f'<div class="ci"><div></div><div class="cap" style="font-size:inherit;color:#5A6B6B">{E(hdr[1])}</div><div></div><div class="cap" style="font-size:inherit;color:#B3402A">{E(hdr[2])}</div></div>'
    return f'<div class="cmp">{heads}{items}</div>'


def body_points(art, soc, lang, size):
    _, rows = fig_rows(art, soc, lang)
    hdr, data = rows[0], rows[1:]
    items = "".join(f'<div class="pi"><div class="k">{E(r[0])}</div><div class="v">{E(r[1])}</div></div>' for r in data)
    return f'<div class="cap" style="color:#B3402A">{E(hdr[1])}</div><div class="pts">{items}</div>'


def body_todo(art, soc, lang, n):
    # 図解用に短くした「やること」（figure_todo_ja/vi）があればそれを、なければ記事の「やること」を使う
    items = soc.get(f"figure_todo_{lang}") or art.get(f"todo_{lang}") or []
    return f'<div class="cap">{E(TXT[lang]["todo"])}</div><ul>' + "".join(f"<li>{E(x)}</li>" for x in items[:n]) + "</ul>"


def page(art, soc, lang, size):
    s = SIZES[size]
    t = TXT[lang]
    typ = (art.get("figure") or {}).get("type", "")
    imp = art.get("impact", "")
    imp = IMPACT_VI.get(imp, imp) if lang == "vi" else imp
    summ = soc.get(f"summary_{lang}") or art.get(f"title_{lang}", "")
    _, rows = fig_rows(art, soc, lang)
    if typ == "金額表" and len(rows) >= 2:
        main = body_amount(art, soc, lang, size)
    elif typ == "比較" and len(rows) >= 2 and len(rows[0]) >= 3:
        main = body_compare(art, soc, lang, size)
    elif typ == "ポイント" and len(rows) >= 2 and len(rows[0]) >= 2:
        main = body_points(art, soc, lang, size)
    else:
        main = ""
    todo_n = 2 if size == "square" else (0 if main else 3)
    body = main + (body_todo(art, soc, lang, todo_n) if todo_n else "")
    checked = (art.get("reviewed_at") or "")[:10] or "—"
    font = "'Noto Sans CJK JP','Noto Sans JP',sans-serif" if lang == "ja" else "'Inter','Be Vietnam Pro','Noto Sans CJK JP',sans-serif"
    css = CSS % dict(s, font=font)
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><style>{css}</style></head><body>'
            f'<div class="f" id="f"><div class="hd"><div class="t"><small>{E(t["series"])} ｜ {E(imp)}</small><b>{E(summ)}</b></div>{head_icon(art)}</div>'
            f'<div class="bd" id="bd">{body}</div>'
            f'<div class="ft"><b>HR insight</b><span>{E(t["basis"])}: {E(art.get("law_no", "—"))}</span>'
            f'<span>{E(t["checked"])} {E(checked)}</span><span>{E(t["legal"])}</span></div></div></body></html>')


def render(jobs, outdir):
    """jobs: [(art, soc)]。はみ出しがあれば、その画像は作らずに一覧で返す"""
    from playwright.sync_api import sync_playwright
    outdir.mkdir(parents=True, exist_ok=True)
    made, bad = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for art, soc in jobs:
            for lang in ("ja", "vi"):
                for size in ("square", "wide"):
                    s = SIZES[size]
                    pg = b.new_page(viewport={"width": s["w"], "height": s["h"]})
                    pg.set_content(page(art, soc, lang, size))
                    pg.wait_for_timeout(150)
                    over = pg.evaluate("""()=>{const b=document.getElementById('bd');
                        if(b.scrollHeight>b.clientHeight+1) return 'body';
                        for(const e of document.querySelectorAll('.hd b,td,.ci>div,li')){ if(e.scrollWidth>e.clientWidth+1) return e.textContent.slice(0,30); }
                        return ''}""")
                    name = f'{art["id"]}-{lang}-{size}.png'
                    if over:
                        bad.append(f"{name}: 枠に収まりません（{over}）")
                    else:
                        pg.screenshot(path=str(outdir / name))
                        made.append(name)
                    pg.close()
        b.close()
    return made, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--draft"); ap.add_argument("--social"); ap.add_argument("--out")
    a = ap.parse_args()
    jobs = []
    if a.draft:
        art = json.loads(pathlib.Path(a.draft).read_text(encoding="utf-8"))
        soc = json.loads(pathlib.Path(a.social).read_text(encoding="utf-8")) if a.social else {}
        jobs.append((art, soc))
    else:
        for f in sorted(ART.glob("*.json")):
            art = json.loads(f.read_text(encoding="utf-8"))
            if art.get("approved") is not True or (a.ids and art["id"] not in a.ids):
                continue
            sf = SOC / f.name
            jobs.append((art, json.loads(sf.read_text(encoding="utf-8")) if sf.exists() else {}))
    made, bad = render(jobs, pathlib.Path(a.out) if a.out else OUT)
    print("作った画像:", ", ".join(made) or "なし")
    if bad:
        print("作らなかった画像（文を短くしてください）:\n  " + "\n  ".join(bad))
        sys.exit(1)


if __name__ == "__main__":
    main()
