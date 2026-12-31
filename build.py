#!/usr/bin/env python3
"""HRサイト（HR Hands。運営 SPACE A）の静的ページを作るスクリプト。

デザインは、全体図のサイトデザインVer0.3（日本語・ベトナム語）と同じトーン。
content/articles/*.json（承認済みの記事）から、次のファイルを site/ に書き出す。
- site/index.html          トップページ
- site/articles/index.html 記事一覧
- site/articles/<ID>.html  記事ページ（日越）
- site/legal/index.html    ご利用について（免責）
- site/data/articles.json  記事の一覧データ
- site/sitemap.xml         検索エンジン向けの一覧（日越の対応つき）

言語ごとにURLを分ける（SEOのため。2026-12-23決定）
- ベトナム語（メイン）：/ 　例）/articles/L-001.html
- 日本語　　　　　　　：/ja/ 例）/ja/articles/L-001.html
各ページに hreflang（もう一方の言語版の場所）と canonical を入れる。x-default はベトナム語。
画像・CSSなどの共通ファイルは /assets/ に1つだけ置く。

使い方：python3 build.py
- 承認済み（"approved": true）の記事だけを公開する。
- --include-drafts を付けると、未承認の記事も「確認中」として出す（関係者の確認用。コミットしない）。
外部ライブラリは使わない（Pythonの標準機能だけで動く）。
"""
import html
import json
import os
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).parent
SITE = ROOT / "site"
CONTENT = ROOT / "content" / "articles"
TOPICS = ROOT / "content" / "topics"
INCLUDE_DRAFTS = "--include-drafts" in sys.argv
UPDATED = "2026-12-25"  # トップの「最終更新」。記事を公開したら更新する
E = html.escape
# 公開するURLの先頭。独自ドメインが決まったらここ（または環境変数 SITE_URL）を変える
SITE_URL = os.environ.get("SITE_URL", "https://space-a-hr.pages.dev").rstrip("/")
LANGS = ("vi", "ja")  # 先頭がメイン（サイトのルートに置く）
LANG = "vi"  # いま書き出している言語。main() が切り替える
HAND_TOOLS = ("calc", "docs")  # 年末〜1月の報告ツール（tools_src/reports.html）は2026-12-30に外し、HRカレンダーへ転送  # 手で作ったツールページ（build.py は言語の設定だけ差し込む）
TOOL_LIST = [  # ツール・書式の一覧（メニュー・フッター・ツール一覧・「ほかのツール」で共通に使う）
    # (場所, アイコン, 名前（日・越）, 一言（日・越）, グループ)
    ("tools/check/index.html", "check", "自社チェック（10問）", "Tự kiểm tra DN (10 câu)", "自社が見るべきテーマと期限がわかる", "Biết chủ đề và thời hạn DN cần chú ý", "know"),
    ("tools/impact/index.html", "spark", "改正の影響チェック", "Kiểm tra ảnh hưởng", "新しい法令ごとの対応と報告書", "Việc cần làm và báo cáo theo văn bản mới", "know"),
    ("tools/payroll/index.html", "check", "給与チェック", "Kiểm tra lương", "最低賃金・保険の上限・残業を、1人でも全員分でも確かめる", "Kiểm tra lương tối thiểu, trần bảo hiểm, làm thêm cho 1 người hoặc cả công ty", "calc"),
    ("tools/calc/index.html", "calc", "手取り・残業代・退職手当の計算", "Tính thực nhận, làm thêm, trợ cấp thôi việc", "1人分の手取り・会社負担・残業代・退職手当の金額を出す", "Tính số tiền thực nhận, chi phí DN, làm thêm, trợ cấp thôi việc cho 1 người", "calc"),
    ("tools/calendar/index.html", "cal", "HRカレンダー", "Lịch HR", "1年分の納付・報告の期限、祝日、法改正", "Hạn đóng, báo cáo, ngày lễ, văn bản mới trong 1 năm", "do"),
    ("tools/onboard/index.html", "users", "入社・退職のチェックリスト", "Danh sách kiểm tra vào làm · nghỉ việc", "人が入るとき・辞めるときにやることを順番に", "Việc cần làm theo thứ tự khi vào làm, nghỉ việc", "do"),
    ("tools/rules/index.html", "scale", "就業規則・労働契約の改正点チェック", "Rà soát nội quy, hợp đồng", "新しい法令に合わせて直すところを確かめる", "Kiểm tra chỗ cần sửa theo luật mới", "do"),
    ("tools/docs/index.html", "doc", "書類のかんたん作成", "Lập văn bản nhanh", "日越の社内書類10種（Word・PDF）", "10 mẫu văn bản song ngữ (Word · PDF)", "do"),
]
TOOL_KICKER = {"calc": "CALCULATOR", "reports": "REPORT PREP", "docs": "DOCUMENTS"}
TOOL_TITLES = {  # 手で作ったツールページの <title>（日, 越）
    "calc": ("計算ツール（手取り・残業代・退職手当）", "Công cụ tính (thực nhận, làm thêm giờ, trợ cấp thôi việc)"),
    "reports": ("行政報告の提出準備（年末〜1月の報告）", "Chuẩn bị nộp báo cáo hành chính (cuối năm – tháng 1)"),
    "docs": ("書類のかんたん作成（日越・ベトナム書式）", "Lập văn bản nhanh (song ngữ Nhật–Việt, thể thức Việt Nam)"),
}


TODAY = __import__('datetime').date.today().isoformat()


def A():
    """言語のルートから、共通ファイル（/assets/）までの差。日本語版は1つ深い"""
    return "../" if LANG == "ja" else ""


def abs_url(lang, path):
    """そのページの絶対URL。path は言語のルートからの場所（index.html は省く）"""
    path = "" if path == "index.html" else path.replace("/index.html", "/")
    return f"{SITE_URL}/{'ja/' if lang == 'ja' else ''}{path}"

# ---------- 小さな部品 ----------
ICON = {
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "doc": '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/>',
    "scale": '<path d="M12 3v18M7 21h10M4 7h16"/><path d="M4 7l-2.5 6h5zM20 7l-2.5 6h5z"/>',
    "spark": '<path d="M12 3l1.8 4.6L18.5 9l-4.7 1.6L12 15l-1.8-4.4L5.5 9l4.7-1.4z"/><path d="M18 15l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "cal": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "calc": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 11h2M12 11h2M8 15h2M12 15h2M16 11v6"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 10h8M8 13h5"/>',
    "play": '<circle cx="12" cy="12" r="9"/><path d="M10 8.5l5.5 3.5-5.5 3.5z"/>',
    "users": '<circle cx="9" cy="9" r="3.2"/><path d="M3.5 19c.6-3 2.8-4.6 5.5-4.6s4.9 1.6 5.5 4.6"/><circle cx="17" cy="9.5" r="2.6"/><path d="M16 14.6c2.4.1 4 1.6 4.5 4.4"/>',
    "live": '<rect x="3" y="6" width="13" height="12" rx="2"/><path d="M16 10l5-3v10l-5-3z"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "msg": '<path d="M4 4h16v12H8l-4 4z"/>',
}


def ic(name, size=22, color="#336666", sw=1.9):
    return (f'<svg class="icon" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[name]}</svg>')


def t(ja, vi, tag="span", attrs=""):
    """日越の両方を持つ要素。本文は書き出している言語（LANG）で入れる。
    data-ja / data-vi は両方の文言の控え（翻訳の確認用）。表示の切り替えはURLで行う"""
    return f'<{tag}{attrs} data-ja="{E(ja)}" data-vi="{E(vi)}">{E(ja if LANG == "ja" else vi)}</{tag}>'


def badge(ja, vi, kind="ok", icon=""):
    return f'<span class="badge b-{kind}">{icon}{t(ja, vi)}</span>'


# ---------- ページの外枠（ヘッダー・フッター） ----------
def related_tools(path, up):
    """ツールのページの下に「ほかのツール」を並べる（ツール一覧のページには出さない）"""
    if not path.startswith("tools/") or path == "tools/index.html":
        return ""
    cards = "".join(f'<a class="rt-card" href="{up}{x[0]}"><span class="ib">{ic(x[1], 20)}</span><span>{t(x[2], x[3], "b")}{t(x[4], x[5], "small")}</span></a>'
                    for x in TOOL_LIST if not path.startswith(x[0].rsplit("/", 1)[0] + "/"))
    return (f'<section class="rt"><div class="wrap"><div class="rt-hd">{t("ほかのツール・書式", "Công cụ · biểu mẫu khác", "h2")}'
            f'<a href="{up}tools/index.html">{t("ツール一覧 →", "Tất cả công cụ →")}</a></div><div class="rt-grid">{cards}</div></div></section>')



def page(title_ja, title_vi, body, path, desc_ja="", desc_vi="", head_extra=""):
    """path：言語のルートからの場所（例 articles/L-001.html）。深さもここから決める"""
    depth = path.count("/")
    up = "../" * depth
    title = title_ja if LANG == "ja" else title_vi
    desc = desc_ja if LANG == "ja" else desc_vi
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{abs_url(l, path)}">' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{abs_url(LANGS[0], path)}">'
    to_vi = up + "../" + path if LANG == "ja" else path.split("/")[-1]
    to_ja = up + "ja/" + path if LANG == "vi" else path.split("/")[-1]
    langsw = (f'<a href="{to_vi}" hreflang="vi" lang="vi" aria-current="{"true" if LANG == "vi" else "false"}">Tiếng Việt</a>'
              f'<a href="{to_ja}" hreflang="ja" lang="ja" aria-current="{"true" if LANG == "ja" else "false"}">日本語</a>')
    trust = [("政府の公式発表をもとに作成", "Dựa trên văn bản chính thức của Chính phủ"),
             (f"最終更新 {UPDATED}", f"Cập nhật {UPDATED}"),
             ("入力した内容はブラウザの中だけで処理", "Dữ liệu nhập chỉ xử lý trong trình duyệt")]
    titems = "".join(f'<span>{ic("check", 15, "#9FD3D3", 2.4)}{t(a, b)}</span>' for a, b in trust)
    # メニュー：4つにまとめる（2026-12-30）。「法令を知る」「ツール・書式」は中に一覧を持つ
    groups = [("start/index.html", "はじめての方へ", "Dành cho người mới", None),
              ("", "法令を知る", "Tìm hiểu pháp luật", [
                  ("topics/index.html", "法令を調べる（15テーマ）", "Tra cứu pháp luật (15 chủ đề)", "いまのルールと会社がやること", "Quy định hiện hành và việc cần làm"),
                  ("updates/index.html", "最新の法令", "Pháp luật mới", "これから施行される法令の要点", "Ý chính văn bản sắp có hiệu lực"),
                  ("articles/index.html", "実務の解説", "Hướng dẫn thực hành", "手順とチェックリスト", "Các bước và danh sách kiểm tra"),
                  ("glossary/index.html", "用語集", "Thuật ngữ", "労働・社会保険・税の用語", "Thuật ngữ lao động, BHXH, thuế")]),
              ("", "ツール・書式", "Công cụ · Biểu mẫu",
               [("tools/index.html", "ツール一覧", "Tất cả công cụ", "目的から選ぶ（すべて無料・登録なし）", "Chọn theo mục đích (miễn phí, không cần đăng ký)")]
               + [(x[0], x[2], x[3], x[4], x[5]) for x in TOOL_LIST]),
              ("index.html#learn", "学ぶ・つながる", "Học · Kết nối", None)]
    cur = path
    def gitem(h, a, b, sub):
        if not sub:
            on = ' aria-current="page"' if h == cur else ""
            return f'<a class="gn-top" href="{up}{h}"{on}>{t(a, b)}</a>'
        on = " on" if any(x[0] == cur or (x[0].split("/")[0] in ("topics", "updates", "articles", "glossary") and cur.split("/")[0] == x[0].split("/")[0]) for x in sub) else ""
        links = "".join(f'<a href="{up}{x[0]}" title="{E(x[3] if LANG == "ja" else x[4])}">{t(x[1], x[2], "b")}</a>' for x in sub)
        return (f'<div class="gn-dd{on}"><button type="button" class="gn-top" aria-haspopup="true">{t(a, b)}'
                f'<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></button>'
                f'<div class="gn-menu">{links}</div></div>')
    navh = "".join(gitem(*g) for g in groups)
    return f"""<!DOCTYPE html>
<html lang="{LANG}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{E(title)} | HR Hands</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{abs_url(LANG, path)}">
{alts}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;900&family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="icon" href="{up}{A()}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{up}{A()}assets/site.css">
<script src="{up}{A()}assets/lang.js"></script>
{head_extra}
</head>
<body>
<div class="trust"><div class="wrap"><div class="items">{titems}</div>
<nav class="lang" aria-label="言語 / Ngôn ngữ">{langsw}</nav></div></div>
<header class="site-head"><div class="wrap">
<a class="logo" href="{up}index.html" aria-label="HR Hands"><svg class="lmark" width="46" height="40" viewBox="0 0 116 100" aria-hidden="true"><circle cx="14" cy="16" r="10" fill="#279F9F"/><circle cx="58" cy="16" r="10" fill="#336666"/><circle cx="102" cy="16" r="10" fill="#E8A65D"/><path d="M14 58 Q36 70 58 58 Q80 70 102 58" fill="none" stroke="#336666" stroke-width="10" stroke-linecap="round"/><line x1="14" y1="38" x2="14" y2="94" stroke="#279F9F" stroke-width="14" stroke-linecap="round"/><line x1="58" y1="38" x2="58" y2="94" stroke="#336666" stroke-width="14" stroke-linecap="round"/><line x1="102" y1="38" x2="102" y2="94" stroke="#E8A65D" stroke-width="14" stroke-linecap="round"/></svg><span class="words"><b>HR <span class="lh">Hands</span></b></span></a>
<input type="checkbox" id="gnT" class="gn-t"><label for="gnT" class="gn-btn"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>{t("メニュー", "Menu")}</label>
<nav class="gnav" aria-label="{"メインメニュー" if LANG == "ja" else "Menu chính"}">{navh}</nav>
{t("試用版", "Bản dùng thử", "span", ' class="trial-pill"')}
</div></header>
<main>
{body}
{related_tools(path, up)}
</main>
<footer class="site-foot"><div class="wrap">
<div class="cols">
<div><div class="brand"><svg class="lmark" width="40" height="34" viewBox="0 0 116 100" aria-hidden="true"><circle cx="14" cy="16" r="10" fill="#9FD3D3"/><circle cx="58" cy="16" r="10" fill="#FFFFFF"/><circle cx="102" cy="16" r="10" fill="#E8A65D"/><path d="M14 58 Q36 70 58 58 Q80 70 102 58" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round"/><line x1="14" y1="38" x2="14" y2="94" stroke="#9FD3D3" stroke-width="14" stroke-linecap="round"/><line x1="58" y1="38" x2="58" y2="94" stroke="#FFFFFF" stroke-width="14" stroke-linecap="round"/><line x1="102" y1="38" x2="102" y2="94" stroke="#E8A65D" stroke-width="14" stroke-linecap="round"/></svg><span>HR <span class="lh">Hands</span></span></div><div class="lines" style="margin-top:10px">{t("運営：", "Vận hành: ")}SPACE A Co.,Ltd<br>30th, 7 Quang Trung, Hải Châu 1 Ward, Hải Châu District, Đà Nẵng</div>
<div class="lines" style="margin-top:12px">{t("個人情報は集めていません", "Không thu thập thông tin cá nhân")}<br>{t("入力はブラウザの中だけで処理", "Dữ liệu nhập chỉ xử lý trong trình duyệt")}</div></div>
<div><b>{t("法令を知る", "Tìm hiểu pháp luật")}</b><div class="lines"><a href="{up}start/index.html">{t("はじめての方へ", "Dành cho người mới")}</a><br><a href="{up}topics/index.html">{t("法令を調べる（15テーマ）", "Tra cứu pháp luật (15 chủ đề)")}</a><br><a href="{up}updates/index.html">{t("最新の法令", "Pháp luật mới")}</a><br><a href="{up}articles/index.html">{t("実務の解説", "Hướng dẫn thực hành")}</a>{('<br><a href="' + up + 'glossary/index.html">' + t("用語集", "Thuật ngữ") + '</a>') if GLOSSARY else ""}</div></div>
<div><b>{t("ツール・書式（無料）", "Công cụ · Biểu mẫu (miễn phí)")}</b><div class="lines">{"<br>".join(f'<a href="{up}{x[0]}">{t(x[2], x[3])}</a>' for x in TOOL_LIST)}<br><a href="{up}tools/index.html">{t("ツール一覧 →", "Tất cả công cụ →")}</a></div></div>
<div><b>{t("サイトについて", "Về trang web")}</b><div class="lines"><a href="{up}index.html#learn">{t("学ぶ・つながる（2027年〜）", "Học · Kết nối (từ 2027)")}</a><br><a href="{up}legal/index.html">{t("ご利用について", "Điều khoản sử dụng")}</a></div></div>
</div>
<div class="legal">{t("掲載内容は公開されている法令にもとづく一般的な情報と、書類作成の補助です。法的助言ではありません。最終的な判断と提出の責任はご利用の会社にあります。重要な判断は社内の担当者や専門家にご確認ください。", "Nội dung là thông tin chung dựa trên văn bản pháp luật đã công bố và công cụ hỗ trợ soạn hồ sơ, không phải tư vấn pháp lý. Quyết định cuối cùng và trách nhiệm nộp hồ sơ thuộc về doanh nghiệp sử dụng. Vui lòng xác nhận với người phụ trách nội bộ hoặc chuyên gia trước khi quyết định.")}</div>
</div></footer>
</body>
</html>
"""


# ---------- 記事 ----------
THUMBS = {"wage": "wage", "penalty": "penalty", "insurance": "insurance", "data": "data"}


def load_articles():
    items = []
    for p in sorted(CONTENT.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("approved") or INCLUDE_DRAFTS:
            items.append(d)
    items.sort(key=lambda d: d.get("deadline", ""), reverse=True)
    return items


def as_list(v):
    if isinstance(v, list):
        return v
    if isinstance(v, str) and v.startswith("["):
        try:
            return json.loads(v.replace("'", '"'))
        except json.JSONDecodeError:
            return [v]
    return [v] if v else []


def badges(d):
    out = []
    if not d.get("approved"):
        out.append(badge("下書き（確認中）", "Bản nháp (đang kiểm tra)", "warn"))
    elif d.get("impact") == "対応必須":
        out.append(badge("対応必須", "Bắt buộc thực hiện", "warn"))
    else:
        out.append(badge("要確認", "Cần kiểm tra", "mute"))
    if d.get("approved") and d.get("needs_lawyer") and d.get("lawyer_ok"):
        out.append(badge("弁護士確認済み", "Luật sư đã kiểm tra", "ok", ic("scale", 12, "#1E6B4E", 2.2)))
    return "".join(out)


def thumb(d, up=""):
    # 記事ごとの絵（guide-*.svg、pipeline/visuals/article_thumbs.py で作る）があればそれを使う
    th = d.get("thumb", "")
    name = th if th.startswith("guide-") and (SITE / "assets" / "illust" / f"{th}.svg").exists() else THUMBS.get(th, "penalty")
    return f'<img src="{up}{A()}assets/illust/{name}.svg" alt="">'


def article_card(d, up="", excerpt=False):
    """抜粋（リード文）は出さない（代表の指示 2026-12-26）。excerpt=True のときだけ出す"""
    dl = d.get("deadline", "")
    return (f'<a class="post-card" href="{up}articles/{E(d["id"])}.html"><div class="th">{thumb(d, up)}</div><div class="body">'
            f'<div style="display:flex;gap:6px;flex-wrap:wrap">{badges(d)}</div>'
            f'{t(d["title_ja"], d["title_vi"], "div", " class=\"t\"")}'
            + (f'{t(d["lead_ja"], d["lead_vi"], "div", " class=\"s\"")}' if excerpt else "")
            + f'<div class="meta">{t("施行 " + dl, "Hiệu lực " + dl)}{t("出典 政府の公式発表", "Nguồn: văn bản chính thức")}</div>'
            f'</div></a>')


def empty_card(up=""):
    return (f'<div class="empty-card"><img src="{up}{A()}assets/illust/wage.svg" alt=""><div>'
            f'{t("最初の実務解説を準備しています", "Bài hướng dẫn thực hành đầu tiên đang được chuẩn bị", "b")}'
            f'{t("例：1月の行政報告の準備、テト賞与の決め方、駐在員を受け入れるときの手続き一式。担当者と専門家が確認したものから載せます。新しい法令は「最新の法令」で図解つきで紹介しています。", "Ví dụ: chuẩn bị báo cáo tháng 1, cách quyết định thưởng Tết, thủ tục khi nhận chuyên gia nước ngoài. Chỉ đăng bài đã được người phụ trách và chuyên gia kiểm tra. Văn bản mới được giới thiệu (có hình minh họa) tại “Pháp luật mới”.", "p")}'
            f'<a href="{up}updates/index.html" style="font-weight:700;font-size:14px">{t("最新の法令を見る →", "Xem pháp luật mới →")}</a>'
            f'</div></div>')


def review_note(d):
    """根拠・確認日の表示（CLAUDE.md：画面には根拠・更新日を入れる）。確認した人の名前は出さない"""
    day = (d.get("reviewed_at") or "")[:10]
    law = d.get("law_no", "")
    ja = "AIが法令データベースの確定データから下書きし、編集担当が原文と照らして確認しました。"
    vi = "AI soạn nháp từ dữ liệu đã xác nhận trong cơ sở dữ liệu pháp luật; biên tập viên đã đối chiếu với văn bản gốc."
    if d.get("needs_lawyer") and d.get("lawyer_ok"):
        ja += "弁護士も確認しています。"
        vi += " Luật sư cũng đã kiểm tra."
    meta = t(f"根拠：{law}　確認日：{day or '—'}", f"Căn cứ: {law}　Ngày kiểm tra: {day or '—'}")
    return f'<p class="note">{t(ja, vi)}<br>{meta}</p>'


def article_page(d):
    rows = (d.get("figure") or {}).get("rows") or []
    table = ""
    if rows:
        head = "".join(f"<th>{E(c)}</th>" for c in rows[0])
        body = "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
        table = f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"
    todo_ja, todo_vi = as_list(d.get("todo_ja")), as_list(d.get("todo_vi"))
    todos = "".join(t(a, todo_vi[i] if i < len(todo_vi) else a, "li") for i, a in enumerate(todo_ja))
    srcs = "".join(f'<li><a href="{E(u)}" rel="noopener">{E(u)}</a></li>' for u in as_list(d.get("sources")))
    # 図解の画像（pipeline/visuals/figures.py で作って site/assets/figures に置いたもの）
    fname = f'{d["id"]}-{LANG}-wide.png'
    fig_img = (f'<figure class="fig-img"><img src="../{A()}assets/figures/{fname}" alt="{E(d.get("title_" + LANG, ""))}" width="1200" height="630" loading="lazy"></figure>'
               if (SITE / "assets" / "figures" / fname).exists() else "")
    # 実務の解説（kind: guide）：図（用語集と同じSVG）・見出しごとの本文・表・箇条書き（日越）
    def svgfig(f):
        return ('<figure class="gl-figbox">' + glossary_fig.render(f, LANG) + glossary_fig.render(f, LANG, narrow=True) + '</figure>') if f else ""
    secs = svgfig(d.get("fig"))
    for sc in d.get("sections", []):
        secs += f'<h2>{t(sc.get("h_ja", ""), sc.get("h_vi", ""))}</h2>'
        rowsx = sc.get("table_" + LANG) or sc.get("table_ja")
        if rowsx:
            secs += ('<div class="tbl-scroll"><table><thead><tr>' + "".join(f"<th>{E(c)}</th>" for c in rowsx[0]) + "</tr></thead><tbody>"
                     + "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in r) + "</tr>" for r in rowsx[1:]) + "</tbody></table></div>")
        lj, lv = as_list(sc.get("list_ja")), as_list(sc.get("list_vi"))
        if lj:
            secs += '<ul class="facts">' + "".join(t(a, lv[i] if i < len(lv) else a, "li") for i, a in enumerate(lj)) + "</ul>"
        secs += svgfig(sc.get("fig"))
        if sc.get("p_ja"):
            secs += t(sc["p_ja"], sc.get("p_vi", sc["p_ja"]), "p", ' class="small-note"')
    upd = next((u for u in UPDATES if u.get("law_id") == d["id"] or u.get("id") in d.get("related_updates", [])), None)
    rel = ""
    if upd:
        slug = d.get("hub_slug") or upd.get("hub_slug", "")
        rel = (f'<h2>{t("あわせて見る", "Xem thêm")}</h2><div class="upd-list">{update_card(upd, "../")}'
               + (f'<a class="upd-card" href="../topics/{slug}.html">{topic_icon(slug, "../", 52)}<div class="b">{t("このテーマのいまのルール", "Quy định hiện hành của chủ đề", "div", CLS_T)}<div class="m">{t("いまの結論・会社がやること・改正の履歴", "Kết luận · việc cần làm · lịch sử sửa đổi")}</div></div></a>' if slug else "")
               + '</div>')
    body = f"""<div class="page-head"><div class="wrap">
<div style="display:flex;gap:6px;flex-wrap:wrap">{badges(d)}</div>
{t(d["title_ja"], d["title_vi"], "h1")}
<p class="sub">{t(d["title_vi"], d["title_ja"])}</p>
</div></div>
<div class="wrap"><article class="post">
{t(d["lead_ja"], d["lead_vi"], "p", ' class="lead"')}
{fig_img}
{table}
{wr_cta("../topics/minimum-wage.html#region-check") if d["id"] == "A-001" else ""}
{secs}
<h2>{t("会社がやること", "Doanh nghiệp cần làm")}</h2>
<ul class="todo">{todos}</ul>
{rel}
<details class="src-box"><summary>{t("出典を見る", "Xem nguồn")}<span class="cnt">{len(as_list(d.get("sources")))}</span></summary><ul class="srcs">{srcs}</ul></details>
<p class="note">{t(d.get("disclaimer_ja", ""), d.get("disclaimer_vi", ""))}</p>
{review_note(d)}
</article></div>"""
    return page(d["title_ja"], d["title_vi"], body, f'articles/{d["id"]}.html', d["lead_ja"], d["lead_vi"])


# ---------- トップページ ----------
def index_page(items, topics=None):
    topics = topics or {}
    posts = "".join(article_card(d, "", excerpt=False) for d in items[:4]) or empty_card()
    steps = [("doc", "政府の公式発表を集める", "Thu thập văn bản chính thức", "官報・政府ポータル・法令データベースの公式発表をもとにする", "Dựa trên Công báo, Cổng thông tin Chính phủ và cơ sở dữ liệu pháp luật"),
             ("spark", "AIが下書きする", "AI viết bản nháp", "要点と「会社がやること」をわかる言葉に", "Tóm tắt ý chính và “việc công ty cần làm” bằng lời dễ hiểu"),
             ("check", "2つの出典で確かめる", "Đối chiếu 2 nguồn", "担当者が原文と照らし合わせて承認", "Người phụ trách đối chiếu với văn bản gốc rồi duyệt"),
             ("scale", "専門家が確認する", "Chuyên gia kiểm tra", "罰則・税・外国人雇用は弁護士も確認", "Nội dung về xử phạt, thuế, lao động nước ngoài được luật sư kiểm tra")]
    steph = "".join(f'<div class="step"><div class="n"><span class="ib">{ic(i)}</span><span>0{k + 1}</span></div>{t(a, b, "b")}{t(c, d, "p")}</div>'
                    for k, (i, a, b, c, d) in enumerate(steps))
    deadlines = [("01/08", "金", "T6", "労働安全衛生・労災・労働衛生の年次報告", "Báo cáo năm về ATVSLĐ, TNLĐ, y tế lao động", "期限1/10は日曜のため前倒しで", "Hạn 10/01 rơi vào Chủ nhật, nên nộp sớm"),
                 ("01/15", "金", "T6", "失業保険の加入状況報告", "Báo cáo tham gia bảo hiểm thất nghiệp", "内務局へ・2026年分", "Gửi Sở Nội vụ · năm 2026"),
                 ("各省", "", "", "賃金・テト賞与の報告", "Báo cáo tiền lương, thưởng Tết", "期限は省・市の通知を確認", "Hạn theo văn bản của tỉnh/thành phố")]
    dlh = "".join(
        f'<a class="row" href="tools/calendar/index.html"><span class="d"><b>{t(d, "Tỉnh" if d == "各省" else "/".join(d.split("/")[::-1]))}</b>'
        f'{t(f"（{w}）", f"({wv})", "small") if w else ""}</span><span class="x">{t(a, b, "b")}{t(c, e, "small")}</span>{ic("arrow", 18, "#336666", 2.2)}</a>'
        for d, w, wv, a, b, c, e in deadlines)
    tgroups = [("know", "自社に関係することを知る", "Biết điều gì liên quan"), ("calc", "賃金を確かめる・計算する", "Kiểm tra, tính tiền lương"), ("do", "期限を守り、書類をつくる", "Đúng hạn, soạn văn bản")]
    toolh = "".join(f'<div class="tg">{t(gj, gv, "h3")}<div class="tools">'
                    + "".join(f'<a class="tool" href="{x[0]}"><span class="tp"><span class="ib">{ic(x[1], 20)}</span></span>{t(x[2], x[3], "b")}{t(x[4], x[5], "small")}</a>' for x in TOOL_LIST if x[6] == g)
                    + '</div></div>' for g, gj, gv in tgroups)
    svcs = [("play", "動画研修", "Video đào tạo", "法令・給与・社会保険を10〜20分の動画で。見たあとにテストと修了証。", "Video 10–20 phút về pháp luật, lương, BHXH. Có bài kiểm tra và chứng nhận.", "#F7F1E8"),
            ("users", "少人数研修", "Đào tạo nhóm nhỏ", "Zoomで90分、最大4名。講師と対話しながら、自社のケースで練習します。", "90 phút qua Zoom, tối đa 4 người. Thực hành với tình huống của công ty.", "#EAF3F2"),
            ("live", "ライブ勉強会", "Hội thảo trực tuyến", "毎月テーマを決めて、変わる法令と実務を専門家・経験者と話し合います。", "Mỗi tháng một chủ đề, trao đổi với chuyên gia và người có kinh nghiệm.", "#F7F1E8"),
            ("chat", "HRコミュニティ", "Cộng đồng HR", "HR担当者どうしが聞き合える場所。運営スタッフも参加します。", "Nơi người làm HR hỏi đáp lẫn nhau, có nhân viên vận hành tham gia.", "#EAF3F2")]
    svch = "".join(f'<div class="svc soon" style="background:{bg}"><span class="tp"><span class="ib">{ic(i, 26)}</span>{badge("Coming soon・2027年〜", "Coming soon · từ 2027", "warn")}</span>{t(a, b, "b")}{t(c, d, "p")}</div>'
                   for i, a, b, c, d, bg in svcs)
    team = [("team-editor.jpg", "編集担当", "Biên tập", "法令の解説と図解の編集", "Biên tập bài giải thích và hình minh họa"),
            ("team-support.jpg", "利用者サポート", "Hỗ trợ người dùng", "ツールの使い方や質問に回答", "Trả lời câu hỏi và cách dùng công cụ"),
            ("team-supervisor.jpg", "監修", "Thẩm định", "罰則・税・外国人雇用の解説を確認", "Kiểm tra bài về xử phạt, thuế, lao động nước ngoài")]
    teamh = "".join(f'<div class="member"><img src="{A()}assets/img/{f}" alt="" loading="lazy">{t(a, b, "div", " class=\"role\"")}{t(c, d, "p")}</div>'
                    for f, a, b, c, d in team)
    body = f"""
<section class="hero"><div class="wrap">
<div class="left">
<h1>{t("人事の悩み、", "Những trăn trở về nhân sự,")}<br>{t("ひとりで抱えこまなくて", "bạn không cần")}<br>{t("大丈夫です。", "gánh một mình.")}</h1>
<p class="lead">{t("新しい法令を図解でかみくだいてお届けします。すべての解説に政府の出典と確認日を付けます。計算ツールや報告の準備も、無料で使えます。", "Chúng tôi giải thích luật mới bằng hình minh họa dễ hiểu. Mọi bài đều có nguồn chính thức và ngày kiểm tra. Công cụ tính toán và chuẩn bị báo cáo dùng miễn phí.")}</p>
<a class="first-link" href="start/index.html"><span class="ib">{ic("users", 22, "#FFFFFF")}</span><span>{t("はじめての方へ", "Dành cho người mới", "b")}{t("HR担当者のよくある悩みと、このサイトでできること（30秒の紹介動画つき）", "Khó khăn thường gặp của người làm HR và những gì trang này giúp được (kèm video giới thiệu 30 giây)", "small")}</span>{ic("arrow", 18, "#336666", 2.2)}</a>
</div>
<div class="right">
<div class="focus">
<div class="top">{badge("対応必須", "Bắt buộc thực hiện", "warn")}{t("今月の注目", "Nổi bật tháng này")}</div>
<h3>{t("年末〜1月の行政報告、", "Báo cáo hành chính cuối năm – tháng 1:")}<br>{t("期限が近づいています", "sắp đến hạn")}</h3>
<div class="src">{t("2026年分 ・ 自社に当てはまるかも確認", "Năm 2026 · kiểm tra công ty có thuộc diện không")}</div>
<ul>
<li><span class="d num">{t("01/10", "10/01")}</span>{t("労働安全衛生・労災・労働衛生", "ATVSLĐ · TNLĐ · y tế lao động")}</li>
<li><span class="d num">{t("01/15", "15/01")}</span>{t("失業保険の加入状況", "Tham gia bảo hiểm thất nghiệp")}</li>
<li><span class="d">{t("各省", "Tỉnh")}</span>{t("賃金・テト賞与", "Tiền lương, thưởng Tết")}</li>
</ul>
<div class="foot">{badge("根拠の法令を表示", "Ghi rõ căn cứ pháp lý", "ok", ic("check", 13, "#1E6B4E", 2.6))}{badge("確認日 2026.12.17", "Kiểm tra 17/12/2026", "mute")}<a class="badge b-deep" href="tools/calendar/index.html" style="text-decoration:none">{t("HRカレンダーへ →", "Xem Lịch HR →")}</a></div>
</div>
<img class="person" src="{A()}assets/illust/hero.svg" alt="">
</div>
</div></section>


<section class="quick-sec"><div class="wrap">
<div class="quick">
<div class="q-title"><span class="ai">{ic("spark", 24, "#279F9F")}</span>{t("今日は、どれから始めますか？", "Hôm nay bạn muốn bắt đầu từ đâu?")}</div>
<div class="chips">
<a href="tools/check/index.html">{t("うちの会社が見るべき法令は？", "Công ty tôi cần xem luật nào?")}</a>
<a href="tools/payroll/index.html">{t("最低賃金を下回っていない？", "Lương có thấp hơn mức tối thiểu?")}</a>
<a href="tools/calc/index.html">{t("残業代・退職手当を計算", "Tính làm thêm giờ, trợ cấp thôi việc")}</a>
<a href="tools/calendar/index.html">{t("1月の行政報告の期限", "Hạn báo cáo tháng 1")}</a>
<a href="tools/docs/index.html">{t("同意書・通知書を作る", "Soạn văn bản đồng ý, thông báo")}</a>
</div></div>
</div></section>

<section class="pad topics-home" id="topics"><div class="wrap">
<div class="sec-head"><div>{t("テーマから探す", "Tìm theo chủ đề", "h2")}{t("知りたいことの絵を押すと、いまのルールと会社がやることが分かります。", "Bấm vào hình điều bạn muốn biết để xem quy định hiện hành và việc cần làm.", "p", ' class="sec-sub"')}</div><a href="topics/index.html" style="font-size:14px;font-weight:700;text-decoration:none;display:inline-flex;gap:6px;align-items:center">{t("テーマの一覧", "Danh sách chủ đề")}{ic("arrow", 16, "#336666", 2.2)}</a></div>
{topic_tiles(topics, "", True)}
{gl_banner("")}
</div></section>

<section class="pad" id="new"><div class="wrap">
<div class="sec-head"><div>{t("最新の法令", "Pháp luật mới", "h2")}{t("これから施行されるものから順に。担当者が原文と照らして確認しています。", "Ưu tiên văn bản sắp có hiệu lực. Đã được người phụ trách đối chiếu văn bản gốc.", "p", ' class="sec-sub"')}</div><a href="updates/index.html" style="font-size:14px;font-weight:700;text-decoration:none;display:inline-flex;gap:6px;align-items:center">{t("すべての速報", "Tất cả tin nhanh")}{ic("arrow", 16, "#336666", 2.2)}</a></div>
<div class="upd-list">{"".join(update_card(d) for d in sorted([u for u in UPDATES if u.get("effective", "") > TODAY], key=lambda u: u["effective"])[:3] + [u for u in UPDATES if u.get("effective", "") <= TODAY][:3])}</div>
{('<div class="sec-head" style="margin-top:30px"><div>' + t("実務の解説", "Hướng dẫn thực hành", "h3") + '</div><a href="articles/index.html" style="font-size:14px;font-weight:700;text-decoration:none;display:inline-flex;gap:6px;align-items:center">' + t(f"すべての解説（{len(items)}本）", f"Tất cả hướng dẫn ({len(items)} bài)") + ic("arrow", 16, "#336666", 2.2) + '</a></div><div class="posts">' + posts + '</div>') if items else ""}
</div></section>

<section style="padding:8px 0 56px" id="tools"><div class="wrap two">
<div class="cal"><div class="hd"><h2>{ic("cal", 24)}{t("来月までにやること", "Việc cần làm trước tháng sau")}</h2><a href="tools/calendar/index.html" style="font-size:13px;font-weight:700;text-decoration:none">{t("HRカレンダー →", "Lịch HR →")}</a></div>
<div class="list">{dlh}</div></div>
<div class="toolbox"><div class="hd"><h2>{ic("calc", 24)}{t("ツール・書式（すべて無料）", "Công cụ · Biểu mẫu (miễn phí)")}</h2><a href="tools/index.html" style="font-size:13px;font-weight:700;text-decoration:none">{t("ツール一覧 →", "Tất cả công cụ →")}</a></div>
{toolh}
<p style="margin:14px 0 0;font-size:12.5px;color:#4A5656;display:flex;gap:6px;align-items:flex-start">{ic("lock", 16, "#4A5656")}{t("入力した内容はお使いのブラウザの中だけで計算・保存され、SPACE Aのサーバーには送られません。", "Dữ liệu bạn nhập chỉ được tính và lưu trong trình duyệt, không gửi về máy chủ của SPACE A.")}</p>
</div>
</div></section>

<section style="padding:8px 0 64px" id="learn"><div class="wrap">
<div class="sec-head"><div><div class="kicker">LEARN &amp; CONNECT <span class="soon-pill">COMING SOON</span></div>{t("読むだけで終わらせない。学んで、聞き合える。", "Không chỉ đọc. Cùng học và cùng hỏi đáp.", "h2")}</div>{t("準備中です。2027年から、学びと相談の場を順に開きます。", "Đang chuẩn bị. Từ năm 2027, chúng tôi lần lượt mở các hoạt động học tập và tư vấn.", "p")}</div>
<div class="svcs">{svch}</div>
<div class="expert"><span class="ib">{ic("scale", 30, "#FFFFFF")}</span><div class="x"><div style="display:flex;gap:8px;align-items:center">{badge("Coming soon・2028年〜", "Coming soon · từ 2028", "warn")}<span style="font-size:13px;font-weight:700;color:#9FD3D3;letter-spacing:.06em">EXPERT CONSULTATION</span></div>
{t("専門家に短時間で相談する", "Tư vấn ngắn với chuyên gia", "b")}{t("弁護士・税務の専門家に、Zoomで短時間から。細かい確認や、いまの判断へのセカンドオピニオンに。", "Trao đổi ngắn qua Zoom với luật sư, chuyên gia thuế. Phù hợp để kiểm tra chi tiết hoặc lấy ý kiến thứ hai.", "p")}</div></div>
</div></section>

"""
    return page("ベトナムのHR担当者のための法令と実務のサイト", "Pháp luật và nghiệp vụ cho người làm HR tại Việt Nam", body, "index.html",
                "ベトナムのHR担当者向けに、最新の法令を日越で解説し、計算ツール・報告スケジュール・書類作成を提供します。",
                "Giải thích luật mới cho người làm HR tại Việt Nam, kèm công cụ tính toán, lịch báo cáo và lập văn bản miễn phí.")


def list_page(items, topics=None):
    """実務の解説の一覧。テーマで絞り込める1行ずつのリスト（JSがなくても全件見える）"""
    topics = topics or {}
    rank = {"対応必須": 0, "要確認": 1, "参考": 2}
    guides = sorted(items, key=lambda d: d.get("deadline", ""), reverse=True)   # 新しい施行日から
    guides = sorted(guides, key=lambda d: rank.get(d.get("impact"), 3))          # 対応必須を先に（安定ソート）
    hubs = []
    for d in guides:
        h = d.get("hub_slug", "")
        if h and h not in hubs:
            hubs.append(h)
    def tname(h):
        tp = topics.get(h, {})
        return tp.get("title_ja", h), tp.get("title_vi", h)
    chips = (f'<button type="button" class="gd-chip on" data-f="">{t("すべて", "Tất cả")}<b>{len(guides)}</b></button>'
             + "".join(f'<button type="button" class="gd-chip" data-f="{E(h)}">{t(*tname(h))}<b>{sum(1 for d in guides if d.get("hub_slug") == h)}</b></button>' for h in hubs))
    rows = ""
    for d in guides:
        h = d.get("hub_slug", "")
        ja, vi = tname(h)
        dl = d.get("deadline", "")
        rows += (f'<a class="gd-row" data-hub="{E(h)}" href="{E(d["id"])}.html">'
                 + f'<div class="gd-thumb">{thumb(d, "../")}</div>'
                 + f'<div class="gd-main"><div class="gd-meta">{badges(d)}<span class="gd-theme">{topic_icon(h, "../", 18) if h else ""}{t(ja, vi)}</span></div>'
                 + t(d["title_ja"], d["title_vi"], "div", ' class="gd-title"')
                 + '</div>'
                 + (f'<div class="gd-date">{t("施行", "Hiệu lực")}<br><b>{E(dl)}</b></div>' if dl else "")
                 + f'<span class="gd-arrow">{ic("arrow", 18, "#336666", 2.2)}</span></a>')
    js = """<script>
document.querySelectorAll('.gd-chip').forEach(function(b){b.addEventListener('click',function(){
var f=b.getAttribute('data-f');document.querySelectorAll('.gd-chip').forEach(function(x){x.classList.toggle('on',x===b)});
document.querySelectorAll('.gd-row').forEach(function(r){r.style.display=(!f||r.getAttribute('data-hub')===f)?'':'none'});});});
</script>"""
    body = (f'<div class="page-head"><div class="wrap"><div class="ph-row"><div><div class="kicker">ARTICLES</div>{t("実務の解説", "Hướng dẫn thực hành", "h1")}'
            f'{t("いくつもの法令にまたがる人事の仕事を、手順と図解でまとめます。1つの法令の変更は「最新の法令」で紹介しています。", "Tổng hợp các công việc nhân sự liên quan đến nhiều văn bản, kèm các bước và hình minh họa. Thay đổi của từng văn bản được giới thiệu tại “Pháp luật mới”.", "p", CLS_SUB)}</div>'
            f'<img class="ph-ill" src="../{A()}assets/illust/wage.svg" alt=""></div></div></div>'
            f'<section class="pad"><div class="wrap">'
            f'<div class="gd-chips" aria-label="filter">{chips}</div>'
            f'<div class="gd-list">{rows or empty_card("../")}</div>'
            f'{t("対応必須の記事から順に並べています。施行は、記事が扱う法令の施行日です。", "Sắp xếp từ bài “Bắt buộc xử lý”. Ngày hiệu lực là ngày có hiệu lực của văn bản được đề cập.", "p", ' class="small-note"')}'
            f'</div></section>{js}')
    return page("実務の解説", "Hướng dẫn thực hành", body, "articles/index.html",
                "ベトナムの人事の実務（休日カレンダー・個人所得税・社会保険・残業代・労働契約・退職・個人データなど）を、根拠の法令と手順でまとめた解説の一覧。",
                "Danh sách hướng dẫn thực hành nhân sự tại Việt Nam (lịch nghỉ, thuế TNCN, BHXH, làm thêm giờ, hợp đồng, nghỉ việc, dữ liệu cá nhân…) kèm căn cứ pháp lý.")


# ---------- トピック・ハブ（基本の法令） ----------
# 15テーマ（キャンバス「法令コンテンツの全体像」）。content/topics/<slug>.json があり承認済みのものだけページになる
# グループ（色・見出し）。法令に詳しくない人でも「何について知りたいか」から選べるように
GROUPS = [("money", "お金のこと", "Tiền lương, thuế"), ("insurance", "保険のこと", "Bảo hiểm"),
          ("time", "時間と休み", "Thời giờ làm việc, nghỉ ngơi"), ("contract", "契約とルール", "Hợp đồng, nội quy"),
          ("people", "人とデータ", "Con người, dữ liệu"), ("safety", "安全と手続き", "An toàn, thủ tục")]
# (テーマ, 日本語名, ベトナム語名, 優先度, グループ, こんなとき(日), こんなとき(越))
HUBS = [
    ("minimum-wage", "最低賃金", "Lương tối thiểu vùng", 1, "money", "給料が最低額を下回っていないか知りたい", "Muốn biết lương có thấp hơn mức tối thiểu không"),
    ("wages", "賃金・手当・賞与", "Tiền lương · phụ cấp · thưởng", 4, "money", "残業代や深夜の割増を確かめたい", "Muốn kiểm tra tiền làm thêm, phụ cấp ban đêm"),
    ("pit", "個人所得税（給与）", "Thuế TNCN (tiền lương)", 1, "money", "給与の税金と控除の額を知りたい", "Muốn biết thuế và mức giảm trừ"),
    ("social-insurance", "社会保険・失業保険", "BHXH · bảo hiểm thất nghiệp", 1, "insurance", "保険料をいつまでに納めるか知りたい", "Muốn biết hạn đóng bảo hiểm"),
    ("working-hours", "労働時間・残業・深夜", "Thời giờ làm việc · làm thêm · ban đêm", 3, "time", "残業は月に何時間までか知りたい", "Muốn biết làm thêm tối đa bao nhiêu giờ"),
    ("leave", "休日・休暇", "Nghỉ lễ · nghỉ phép", 4, "time", "祝日と年休が何日か知りたい", "Muốn biết số ngày nghỉ lễ, nghỉ phép"),
    ("labor-contract", "労働契約", "Hợp đồng lao động", 3, "contract", "契約の種類や試用期間を知りたい", "Muốn biết loại hợp đồng, thời gian thử việc"),
    ("work-rules", "就業規則・懲戒", "Nội quy · kỷ luật", 4, "contract", "就業規則の登録が必要か知りたい", "Muốn biết có phải đăng ký nội quy không"),
    ("termination", "解雇・退職・退職手当", "Sa thải · nghỉ việc · trợ cấp thôi việc", 4, "contract", "退職の予告や手当を知りたい", "Muốn biết báo trước và trợ cấp khi nghỉ việc"),
    ("foreign-workers", "外国人の雇用", "Lao động nước ngoài", 4, "people", "駐在員の労働許可を確かめたい", "Muốn kiểm tra giấy phép lao động người nước ngoài"),
    ("trade-union", "労働組合・組合費", "Công đoàn · kinh phí công đoàn", 4, "people", "組合費の納め方を知りたい", "Muốn biết cách đóng kinh phí công đoàn"),
    ("personal-data", "従業員の個人データ", "Dữ liệu cá nhân người lao động", 2, "people", "社員の情報の扱い方を知りたい", "Muốn biết cách xử lý thông tin nhân viên"),
    ("safety", "労働安全衛生", "An toàn, vệ sinh lao động", 3, "safety", "安全研修や労災の報告を知りたい", "Muốn biết huấn luyện an toàn, báo cáo tai nạn"),
    ("reports", "労働報告・行政への届出", "Báo cáo lao động · khai báo", 4, "safety", "いつ何を報告するか知りたい", "Muốn biết khi nào báo cáo gì"),
    ("penalties", "罰則（労働・社会保険）", "Xử phạt (lao động · BHXH)", 2, "safety", "違反するとどうなるか知りたい", "Muốn biết vi phạm sẽ bị xử lý thế nào"),
]
HUB = {h[0]: h for h in HUBS}
UPDATES = []
# 統合して移った旧ページ → 新しいページ
MOVED = {f"articles/{x}.html": f"updates/U-{x}.html" for x in ("L-001", "L-031", "L-021")}
MOVED["tools/reports/index.html"] = "tools/calendar/index.html"
MOVED["tools/minwage/index.html"] = "tools/payroll/index.html"  # 最低賃金チェックは給与チェックにまとめた（2026-12-30）  # 年末〜1月の報告ツールを外した（2026-12-30）
ARTICLES = []


def topic_icon(slug, up="", size=64):
    return f'<img class="ticon" src="{up}{A()}assets/icons/topic-{slug}.svg" width="{size}" height="{size}" alt="">'


def topic_tiles(topics, up="", compact=False):
    """テーマのアイコンタイル。compact はトップページ用（名前だけ）"""
    out = ""
    for g, gja, gvi in GROUPS:
        tiles = ""
        for slug, ja, vi, pr, grp, qja, qvi in HUBS:
            if grp != g:
                continue
            on = slug in topics
            draft = "" if (not on or topics[slug].get("approved") is True) else t("下書き", "Bản nháp", "em")
            inner = (f'{topic_icon(slug, up, 48 if compact else 64)}<span class="tx">{t(ja, vi, "b")}'
                     + ("" if compact else t(qja, qvi, "small")) + f'{draft}</span>')
            if on:
                tiles += f'<a class="tile g-{g}" href="{up}topics/{slug}.html">{inner}<span class="go" aria-hidden="true">›</span></a>'
            else:
                tiles += f'<div class="tile g-{g} off">{inner}{t("準備中", "Đang chuẩn bị", "em")}</div>'
        out += tiles if compact else f'<div class="tgroup g-{g}">{t(gja, gvi, "h3")}<div class="tiles">{tiles}</div></div>'
    return f'<div class="tiles compact">{out}</div>' if compact else out


def load_topics():
    out = {}
    if TOPICS.exists():
        for p in sorted(TOPICS.glob("*.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            if d.get("approved") is True or INCLUDE_DRAFTS:
                out[d["id"]] = d
    # 文章が変わったのに絵（ポイント・やることの絵）を見直していない承認済みテーマがあれば、公開しない
    sys.path.insert(0, str(ROOT / "pipeline"))
    from hub_visuals import problems
    bad = {k: problems(d) for k, d in out.items() if d.get("approved") is True and d.get("points") is not None and problems(d)}
    if bad:
        for k, v in bad.items():
            print(f"[止めました] {k}: {'／'.join(v)}（pipeline/hub_visuals.py で絵を見直して --stamp）")
        raise SystemExit(1)
    return out


def wr_cta(href):
    """「地域確認表」への目立つ入口（最低賃金のテーマ・用語集・解説記事に置く）"""
    if not any(x.get("id") == "A-001" for x in ARTICLES):
        return ""
    return (f'<a class="wr-cta" href="{href}"><img src="../{A()}assets/icons/act-search.svg" width="56" height="56" alt="">'
            f'<span>{t("うちの会社は地域いくつ？", "Doanh nghiệp tôi thuộc vùng mấy?", "small")}'
            f'{t("地域確認表で、省・市を選んで調べる", "Tra cứu nhanh: chọn tỉnh, thành trong Bảng tra cứu vùng", "b")}</span>'
            f'<span class="go">{t("調べる", "Tra cứu")} ›</span></a>')


def wage_region_box(up="../"):
    """テーマ「最低賃金」の地域確認表：省・市を選ぶと、ある地域・額・主な場所・残りの地域が出る（入力はブラウザの中だけ）"""
    a = next((x for x in ARTICLES if x.get("id") == "A-001"), None)
    if not a:
        return ""
    sec = next((sc for sc in a.get("sections", []) if sc.get("table_ja") and len(sc["table_ja"][0]) == 5), None)
    amt = next((sc for sc in a.get("sections", []) if (sc.get("table_ja") or [[""]])[0][0] == "地域"), None)
    if not sec or not amt:
        return ""
    rows = (sec.get("table_" + LANG) or sec["table_ja"])[1:]
    rows_ja = sec["table_ja"][1:]
    am = (amt.get("table_" + LANG) or amt["table_ja"])[1:]
    money = {rj[0].replace("地域", ""): (r[2], r[1]) for r, rj in zip(am, amt["table_ja"][1:])}  # I: (2027, 2026)
    data = []
    for r, rj in zip(rows, rows_ja):
        regs = [x.strip() for x in rj[1].split("・")]
        data.append({"n": r[0].rstrip("*＊"), "star": r[0].endswith(("*", "＊")), "regs": regs,
                     "top": rj[2].replace("地域", ""), "ex": r[3], "rest": rj[4].replace("地域", "")})
    opts = "".join(f'<option value="{i}">{E(d["n"])}</option>' for i, d in enumerate(data))
    P = (lambda j, v: j if LANG == "ja" else v)  # JSの中は素の文字列
    lab = P("地域", "Vùng ")
    full = "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in r) + "</tr>" for r in rows)
    head = "".join(f"<th>{E(c)}</th>" for c in (sec.get("table_" + LANG) or sec["table_ja"])[0])
    js_data = json.dumps({"rows": data, "money": money}, ensure_ascii=False)
    T = {
        "pick": P("職場がある省・市を選んでください", "Chọn tỉnh, thành nơi đặt nơi làm việc"),
        "has": P("この省・市にある地域", "Các vùng tại tỉnh, thành này"),
        "top": P("いちばん高い地域の主な場所", "Một số nơi thuộc vùng cao nhất"),
        "rest": P("一覧に名前がない坊・社", "Phường, xã không có tên trong danh mục"),
        "m1": P("月", ""), "m2": P("ドン", " đ/tháng"), "y26": P("2026年", "Năm 2026"), "o": P("（", " ("), "c": P("）", ")"),
        "star": P("この省は、確認に使った資料が1つだけです。政令399/2026の付録で確かめてください。", "Tỉnh này mới được đối chiếu với một nguồn. Vui lòng kiểm tra lại tại Phụ lục Nghị định 399/2026."),
    }
    return f"""<section class="wr-box" id="region-check">
<h2>{t("地域確認表（2027年1月〜）", "Bảng tra cứu vùng (từ 01/2027)")}</h2>
<p class="wr-lead">{t("職場がある省・市を選ぶと、その省・市にある地域と最低賃金の額がわかります。最後に、職場の坊（phường）・社（xã）が「主な場所」や政令の一覧にあるかを確かめてください。名前がなければ「残り」の地域です。", "Chọn tỉnh, thành nơi đặt nơi làm việc để xem các vùng và mức lương tối thiểu. Sau đó kiểm tra phường, xã của nơi làm việc có trong danh mục không; nếu không có thì thuộc vùng của “phần còn lại”.")}</p>
<label class="wr-sel"><span>{T["pick"]}</span><select id="wr-sel"><option value="">—</option>{opts}</select></label>
<div id="wr-out" class="wr-out" aria-live="polite"></div>
<details class="src-box wr-all"><summary>{t("34の省・市の一覧を見る", "Xem bảng 34 tỉnh, thành")}<span class="cnt">{len(rows)}</span></summary>
<div class="tbl-scroll"><table><thead><tr>{head}</tr></thead><tbody>{full}</tbody></table></div></details>
<p class="small-note">{t("地名は政令の一覧どおりベトナム語です。「主な場所」は一部だけです。くわしくは", "Tên địa danh giữ nguyên theo danh mục; “một số nơi” chỉ là một phần. Xem chi tiết tại")} <a href="{up}articles/A-001.html">{E(a["title_" + LANG])}</a>{t("。入力した内容はこの画面の中だけで使い、送信も保存もしません。", ". Lựa chọn chỉ dùng trong trang này, không gửi đi và không lưu lại.")}</p>
<script>(function(){{var D={js_data},T={json.dumps(T, ensure_ascii=False)},L="{lab}";
var sel=document.getElementById("wr-sel"),out=document.getElementById("wr-out");
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return{{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]}})}}
sel.addEventListener("change",function(){{var i=sel.value;if(i===""){{out.innerHTML="";return}}var r=D.rows[+i];
var chips=r.regs.map(function(g){{var m=D.money[g]||["",""];return '<div class="wr-chip wr-'+g.length+(g===r.top?' top':'')+'"><b>'+L+esc(g)+'</b><span>'+T.m1+esc(m[0])+T.m2+'</span><small>'+T.y26+': '+esc(m[1])+'</small></div>'}}).join("");
out.innerHTML='<h3>'+esc(r.n)+'</h3><div class="wr-lb">'+T.has+'</div><div class="wr-chips">'+chips+'</div>'
+'<dl class="wr-dl"><dt>'+T.top+T.o+L+esc(r.top)+T.c+'</dt><dd>'+esc(r.ex)+'</dd><dt>'+T.rest+'</dt><dd><b>'+L+esc(r.rest)+'</b></dd></dl>'
+(r.star?'<p class="wr-star">＊ '+T.star+'</p>':'');}});}})();</script>
</section>"""


def topic_page(d, items, all_topics=()):
    """1テーマ1ページ。いまの結論・表・会社がやること・改正の履歴・関係する記事・ツール・根拠の文書"""
    tb = d.get("table") or {}
    def table(k):
        head = "".join(f"<th>{E(c)}</th>" for c in tb.get(f"head_{k}", []))
        rows = "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in r) + "</tr>" for r in tb.get(f"rows_{k}", []))
        return f'<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table><p class="tnote">{E(tb.get(f"note_{k}", ""))}</p>'
    tbl = table(LANG) if tb else ""
    tj, tv = as_list(d.get("todo_ja")), as_list(d.get("todo_vi"))
    todos = "".join(t(a, tv[i] if i < len(tv) else a, "li") for i, a in enumerate(tj))
    # 絵つきの表示（points / todo_icons があるテーマだけ。素材は pipeline/visuals/action_icons.py）
    act = lambda name, size: f'<img src="../{A()}assets/icons/act-{name}.svg" width="{size}" height="{size}" alt="">'
    pts = d.get("points") or []
    pts_html = "".join(f'<div class="pt">{act(p["icon"], 52)}<div>{t(p["value_ja"], p["value_vi"], "b")}{t(p["label_ja"], p["label_vi"], "small")}</div></div>' for p in pts)
    ti = d.get("todo_icons") or []
    steps = "".join(f'<li class="step"><span class="no">{i + 1}</span>{act(ti[i], 64)}{t(a, tv[i] if i < len(tv) else a, "p")}</li>' for i, a in enumerate(tj)) if len(ti) == len(tj) else ""
    now_html = (f'<section class="now now-ill"><div class="now-body"><div class="k">{t("いまの結論", "Kết luận hiện tại")}</div>'
                f'{t(d["conclusion_ja"], d["conclusion_vi"], "p")}</div><img class="now-fig" src="../{A()}assets/illust/hub-now.svg" alt=""></section>'
                f'<div class="pts">{t("ひと目でわかるポイント", "Điểm chính trong nháy mắt", "div", " class=\"pts-k\"")}<div class="pts-row">{pts_html}</div></div>'
                if pts else f'<section class="now"><div class="k">{t("いまの結論", "Kết luận hiện tại")}</div>{t(d["conclusion_ja"], d["conclusion_vi"], "p")}</section>')
    todo_html = (f'<div class="todo-ill"><img src="../{A()}assets/illust/hub-todo.svg" alt="">{t("上から順に確認しましょう。", "Hãy kiểm tra lần lượt từ trên xuống.", "p")}</div><ol class="steps">{steps}</ol>'
                 if steps else f'<ul class="todo">{todos}</ul>')
    hist = "".join(
        f'<li class="{"cur" if h.get("current") else ""}"><span class="d">{t("適用 " + h["from"], "Áp dụng từ " + h["from"])}</span>'
        f'<b>{E(h["law_no"])}</b>{t(h["ja"], h["vi"], "span", " class=\"x\"")}</li>'
        for h in sorted(d.get("history", []), key=lambda h: h["from"], reverse=True))
    ids = set(d.get("law_ids", []))
    rel = [a for a in items if a.get("id") in ids]
    rel_html = "".join(f'<li><a href="../articles/{E(a["id"])}.html">{t(a["title_ja"], a["title_vi"])}</a></li>' for a in rel)
    tools = "".join(f'<li><a href="../{E(x["href"])}">{t(x["ja"], x["vi"])}</a></li>' for x in d.get("tools", []))
    laws = "".join(f'<li><b>{E(x["law_no"])}</b> {t(x["status_ja"], x["status_vi"])}</li>' for x in d.get("laws", []))
    srcs = "".join(f'<li><a href="{E(u)}" rel="noopener">{E(u)}</a></li>' for u in d.get("sources", []))
    day = (d.get("reviewed_at") or "")[:10]
    flag = "" if d.get("approved") is True else badge("下書き（確認中）", "Bản nháp (đang kiểm tra)", "warn")
    grp = HUB.get(d["id"], (None,) * 5)[4]
    gname = next(((a, b) for g, a, b in GROUPS if g == grp), ("トピック", "Chủ đề"))
    sib = [h for h in HUBS if h[4] == grp and h[0] != d["id"] and h[0] in all_topics]
    sib_html = "".join(f'<a class="tile mini g-{grp}" href="{h[0]}.html">{topic_icon(h[0], "../", 40)}<span class="tx">{t(h[1], h[2], "b")}</span></a>' for h in sib)
    body = f"""<div class="page-head"><div class="wrap">
<div class="crumbs"><a href="../index.html">{t("トップ", "Trang chủ")}</a> › <a href="index.html">{t("法令を調べる", "Tra cứu pháp luật")}</a></div>
<div class="hub-head"><div>
<div style="display:flex;gap:6px;flex-wrap:wrap">{badge(gname[0], gname[1], "mute")}{flag}</div>
{t(d["title_ja"], d["title_vi"], "h1")}
{t(d["lead_ja"], d["lead_vi"], "p", ' class="sub"')}
</div>{topic_icon(d["id"], "../", 112)}</div>
</div></div>
<div class="wrap"><article class="post hub">
{wr_cta("#region-check") if d["id"] == "minimum-wage" else ""}
{now_html}
{tbl}
<h2>{t("会社がやること", "Doanh nghiệp cần làm")}</h2>
{todo_html}
<h2>{t("改正の履歴", "Lịch sử sửa đổi")}</h2>
{f'<ol class="hist">{hist}</ol>' if hist else t("このテーマの改正の履歴は、法令データベースで確認が済んだものから足していきます。", "Lịch sử sửa đổi của chủ đề này sẽ được bổ sung khi đã xác nhận trong cơ sở dữ liệu pháp luật.", "p", ' class="tnote"')}
<div class="hub-links">
<div><h3>{t("使ってみる", "Dùng thử")}</h3><ul>{tools}</ul></div>
<div><h3>{t("関係する解説", "Bài giải thích liên quan")}</h3><ul>{rel_html or t("承認済みの解説ができたら、ここに並びます。", "Bài giải thích đã duyệt sẽ hiện ở đây.", "li")}</ul></div>
<div><h3>{t("根拠の文書", "Văn bản căn cứ")}</h3><ul>{laws}</ul></div>
</div>
{(f'<h2>{t("同じグループのテーマ", "Chủ đề cùng nhóm")}</h2><div class="tiles minis">{sib_html}</div>') if sib_html else ""}
{wage_region_box("../") if d["id"] == "minimum-wage" else ""}
{(f'<h2>{t("このテーマの最新の法令", "Văn bản mới của chủ đề")}</h2><div class="upd-list">' + "".join(update_card(u, "../") for u in UPDATES if u.get("hub_slug") == d["id"]) + '</div>') if any(u.get("hub_slug") == d["id"] for u in UPDATES) else ""}
{(f'<h2>{t("実務の解説", "Hướng dẫn thực hành")}</h2><div class="posts">' + "".join(article_card(a, "../") for a in ARTICLES if a.get("hub_slug") == d["id"]) + '</div>') if any(a.get("hub_slug") == d["id"] for a in ARTICLES) else ""}
<p class="back"><a href="index.html">{t("← テーマの一覧に戻る", "← Quay lại danh sách chủ đề")}</a></p>
<details class="src-box"><summary>{t("出典を見る", "Xem nguồn")}<span class="cnt">{len(d.get("sources", []))}</span></summary><ul class="srcs">{srcs}</ul></details>
<p class="note">{t("このページは公開されている法令をもとにした一般的な解説で、法的助言ではありません。最終的な判断と責任は、利用する会社にあります。個別の判断は専門家にご確認ください。", "Trang này là giải thích chung dựa trên văn bản pháp luật đã công bố, không phải tư vấn pháp lý. Quyết định và trách nhiệm cuối cùng thuộc về doanh nghiệp sử dụng. Vui lòng hỏi chuyên gia cho từng trường hợp cụ thể.")}<br>
{t("AIが法令データベースの確定データから下書きし、編集担当が原文と照らして確認しました。改正があるたびに書き換えます。", "AI soạn nháp từ dữ liệu đã xác nhận trong cơ sở dữ liệu pháp luật; biên tập viên đã đối chiếu với văn bản gốc. Trang được cập nhật mỗi lần có sửa đổi.")}<br>
{t(f"データの確認日：{d.get('data_checked', '—')}　ページの確認日：{day or '—'}", f"Ngày kiểm tra dữ liệu: {d.get('data_checked', '—')}　Ngày kiểm tra trang: {day or '—'}")}</p>
</article></div>"""
    return page(d["title_ja"], d["title_vi"], body, f'topics/{d["id"]}.html', d["lead_ja"], d["lead_vi"])


def gl_banner(up=""):
    """用語集への入口（トップとテーマ一覧に置く）"""
    if not GLOSSARY:
        return ""
    return (f'<a class="ck-banner gl-banner" href="{up}glossary/index.html"><img src="{up}{A()}assets/icons/act-search.svg" width="56" height="56" alt="">'
            f'<span>{t("言葉の意味がわからないときは", "Không hiểu một thuật ngữ?", "small")}'
            f'{t(f"用語集（{len(GLOSSARY)}語・図解つき）で、やさしく調べる", f"Tra cứu dễ hiểu trong Thuật ngữ ({len(GLOSSARY)} từ, có hình minh họa)", "b")}</span><span class="go">›</span></a>')


def topics_index_page(topics):
    body = (f'<div class="page-head"><div class="wrap"><div class="ph-row"><div><div class="kicker">TOPICS</div>{t("法令を調べる（テーマ別）", "Tra cứu pháp luật (theo chủ đề)", "h1")}'
            f'{t("知りたいことに近い絵を選んでください。テーマごとに「いまの結論」と「会社がやること」をまとめています。", "Hãy chọn hình gần với điều bạn muốn biết. Mỗi chủ đề có “kết luận hiện tại” và “việc doanh nghiệp cần làm”.", "p", " class=\"sub\"")}</div>'
            f'<img class="ph-ill" src="../{A()}assets/illust/hero.svg" alt=""></div></div></div>'
            f'<section class="pad"><div class="wrap"><a class="ck-banner" href="../tools/check/index.html"><img src="../{A()}assets/icons/act-list.svg" width="56" height="56" alt=""><span>{t("どれを見ればいいかわからないときは", "Không biết nên xem chủ đề nào?", "small")}{t("自社チェック（10問・3分）で、見るべきテーマを調べる", "Tự kiểm tra (10 câu · 3 phút) để biết chủ đề cần xem", "b")}</span><span class="go">›</span></a>{topic_tiles(topics, "../")}{gl_banner("../")}'
            f'<p class="note">{t("公開されている法令をもとにした一般的な解説で、法的助言ではありません。最終的な判断と責任は利用する会社にあります。", "Giải thích chung dựa trên văn bản pháp luật đã công bố, không phải tư vấn pháp lý. Quyết định và trách nhiệm cuối cùng thuộc về doanh nghiệp sử dụng.")}<br>{t("最終更新 " + UPDATED, "Cập nhật " + UPDATED)}</p></div></section>')
    return page("法令を調べる（テーマ別）", "Tra cứu pháp luật (theo chủ đề)", body, "topics/index.html",
                "ベトナムのHR担当者向けに、最低賃金・社会保険・所得税などのテーマごとに、いまの結論と改正の履歴をまとめています。",
                "Tổng hợp theo chủ đề cho người làm HR tại Việt Nam: lương tối thiểu, BHXH, thuế TNCN… với kết luận hiện tại và lịch sử sửa đổi.")


def legal_page():
    items = [
        ("本サイトの情報は、公開されている法令をもとにした一般的な解説です。法的助言ではありません。", "Thông tin trên trang là giải thích chung dựa trên văn bản pháp luật đã công bố, không phải tư vấn pháp lý."),
        ("計算ツール・書類作成は作成の補助です。内容の確認、最終的な判断、提出の責任はご利用の会社にあります。", "Công cụ tính toán và lập văn bản chỉ mang tính hỗ trợ. Việc kiểm tra nội dung, quyết định cuối cùng và trách nhiệm nộp thuộc về doanh nghiệp sử dụng."),
        ("重要な判断や提出の前には、社内の担当者や専門家（弁護士など）にご確認ください。", "Trước khi quyết định hoặc nộp hồ sơ quan trọng, vui lòng xác nhận với người phụ trách nội bộ hoặc chuyên gia (luật sư...)."),
        ("記事や書類の文面にはAIが作成を補助したものが含まれます。公開前に担当者が確認しています。", "Một số bài viết và văn bản được AI hỗ trợ soạn thảo và đã được người phụ trách kiểm tra trước khi đăng."),
        ("各記事には根拠となる法令と出典、確認日を表示します。法令の改正により内容が古くなる場合があります。", "Mỗi bài viết ghi rõ căn cứ pháp lý, nguồn và ngày kiểm tra. Nội dung có thể không còn phù hợp khi pháp luật thay đổi."),
        ("計算ツール・書類作成に入力した内容は、お使いのブラウザの中だけで処理され、SPACE Aのサーバーには送信・保存されません。", "Dữ liệu nhập vào công cụ chỉ được xử lý trong trình duyệt của bạn, không được gửi hay lưu trên máy chủ của SPACE A."),
    ]
    icons = ["scale", "calc", "users", "spark", "doc", "lock"]
    lis = "".join(f'<li><span class="li-ic">{ic(icons[i % len(icons)] if icons[i % len(icons)] in ICON else "check", 22, "#279F9F", 2)}</span>{t(a, b)}</li>' for i, (a, b) in enumerate(items))
    body = (f'<div class="page-head"><div class="wrap"><div class="ph-row"><div>{badge("案：弁護士確認中", "Bản dự thảo: đang được luật sư kiểm tra", "warn")}'
            f'{t("ご利用について", "Điều khoản sử dụng", "h1")}{t("このサイトを使う前に知っておいてほしい6つのこと", "6 điều nên biết trước khi sử dụng trang", "p", " class=\"sub\"")}</div>'
            f'<img class="ph-ill" src="../{A()}assets/illust/data.svg" alt=""></div></div></div>'
            f'<section class="pad"><div class="wrap"><ul class="icon-list">{lis}</ul></div></section>')
    return page("ご利用について", "Điều khoản sử dụng", body, "legal/index.html",
                "HR Hands（運営：SPACE A）のご利用にあたっての注意（法的助言ではありません）。",
                "Lưu ý khi sử dụng HR Hands (vận hành: SPACE A) (không phải tư vấn pháp lý).")


REG_HELP = ("どの地域か分からないときは → 地域I〜IVの分け方と調べ方", "Chưa biết thuộc vùng nào? → Cách phân vùng I–IV và cách tra cứu")


def reg_help(up):
    """「勤務地の地域」を選ぶ所のすぐ下に置く、地域の分け方の解説（A-001）へのリンク"""
    return f'<a class="reg-help" href="{up}articles/A-001.html">{t(*REG_HELP)}</a>'


def minwage_page():
    data = '{"2026":{"I":[5310000,25500],"II":[4730000,22700],"III":[4140000,20000],"IV":[3700000,17800]},"2027":{"I":[5700000,27400],"II":[5080000,24400],"III":[4450000,21400],"IV":[4040000,19400]}}'
    body = rf"""<div class="page-head"><div class="wrap"><div class="kicker">MINIMUM WAGE CHECK</div>
{t("最低賃金チェック", "Kiểm tra lương tối thiểu", "h1")}
{t("社員の賃金の一覧を貼り付けると、地域の最低賃金を下回っている人がすぐに分かります。", "Dán danh sách lương của nhân viên để biết ngay ai đang thấp hơn mức lương tối thiểu vùng.", "p", ' class="sub"')}
</div></div>
<section class="pad"><div class="wrap mw">
<div class="mw-form">
<label class="mw-l">{t("いつの最低賃金で比べますか", "So sánh với mức lương tối thiểu nào")}</label>
<div class="seg" id="mwYear"><button type="button" data-v="2027" aria-pressed="true">{t("2027年1月1日から", "Từ 01/01/2027")}</button><button type="button" data-v="2026" aria-pressed="false">{t("2026年（いま）", "Năm 2026 (hiện hành)")}</button></div>
<label class="mw-l">{t("勤務地の地域", "Vùng nơi làm việc")}</label>
<div class="seg" id="mwReg"><button type="button" data-v="I" aria-pressed="true">{t("第1地域", "Vùng I")}</button><button type="button" data-v="II" aria-pressed="false">{t("第2地域", "Vùng II")}</button><button type="button" data-v="III" aria-pressed="false">{t("第3地域", "Vùng III")}</button><button type="button" data-v="IV" aria-pressed="false">{t("第4地域", "Vùng IV")}</button></div>
{reg_help("../../")}
<label class="mw-l">{t("賃金の種類", "Hình thức trả lương")}</label>
<div class="seg" id="mwType"><button type="button" data-v="m" aria-pressed="true">{t("月給", "Theo tháng")}</button><button type="button" data-v="h" aria-pressed="false">{t("時給", "Theo giờ")}</button></div>
<div class="mw-min" id="mwMin"></div>
<label class="mw-l" for="mwIn">{t("賃金の一覧（1行に1人）", "Danh sách lương (mỗi dòng 1 người)")}</label>
<textarea id="mwIn" rows="9" placeholder="Nguyen Van A	5500000&#10;Tran Thi B	5200000"></textarea>
<p class="mw-hint">{t("Excelから「名前」と「賃金」の2列をコピーして貼り付けられます。数字だけでも大丈夫です。", "Có thể sao chép 2 cột “Tên” và “Lương” từ Excel để dán. Chỉ có số cũng được.")}</p>
<div class="mw-btns"><button type="button" class="btn btn-main" id="mwRun">{t("チェックする", "Kiểm tra")}</button><button type="button" class="btn btn-line" id="mwSample">{t("見本を入れる", "Điền dữ liệu mẫu")}</button></div>
<p class="mw-hint">{ic("lock", 14, "#4A5656")} {t("入力した内容はこのブラウザの中だけで計算され、どこにも送られません。", "Dữ liệu chỉ được tính trong trình duyệt này, không gửi đi đâu.")}</p>
</div>
<div class="mw-out">
<div id="mwSum" class="mw-sum"></div>
<div style="overflow-x:auto" id="mwTblW" hidden><table class="mw-table"><thead><tr><th>#</th><th>{t("名前", "Tên")}</th><th>{t("賃金", "Lương")}</th><th>{t("最低賃金", "Tối thiểu")}</th><th>{t("判定", "Kết quả")}</th></tr></thead><tbody id="mwRows"></tbody></table></div>
<div class="mw-btns"><button type="button" class="btn btn-line" id="mwCsv" hidden>{t("結果をCSVで保存", "Lưu kết quả (CSV)")}</button></div>
<div class="mw-note">
{t("根拠と注意", "Căn cứ và lưu ý", "b")}
<ul>
<li>{t("2026年：政令293/2025/NĐ-CP（2026年1月1日から）。2027年：政令399/2026/NĐ-CP（2027年1月1日から）。確認日 2026-12-21。", "Năm 2026: Nghị định 293/2025/NĐ-CP (từ 01/01/2026). Năm 2027: Nghị định 399/2026/NĐ-CP (từ 01/01/2027). Ngày kiểm tra 21/12/2026.")}</li>
<li>{t("地域は、事業所（勤務地）の所在地で決まります。どの地域に当たるかは政令の付録の一覧で確認してください。", "Vùng được xác định theo địa bàn nơi hoạt động (nơi làm việc). Vui lòng tra danh mục trong phụ lục của Nghị định.")}</li>
<li>{t("通常の労働時間を働いた場合の、職務・役職に応じた賃金で比べます。どの手当を含めてよいかは扱いが分かれるため、迷う場合は専門家に確認してください。", "So sánh trên mức lương theo công việc hoặc chức danh khi làm đủ thời giờ làm việc bình thường. Việc tính phụ cấp nào vào có nhiều cách hiểu; vui lòng hỏi chuyên gia khi chưa chắc.")}</li>
<li>{t("このツールは確認の補助です。最終的な判断はご利用の会社で行ってください。", "Công cụ chỉ hỗ trợ kiểm tra. Doanh nghiệp tự chịu trách nhiệm quyết định cuối cùng.")}</li>
</ul></div>
</div>
</div></section>
<style>
.mw{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:28px;align-items:start}}
@media(max-width:900px){{.mw{{grid-template-columns:minmax(0,1fr)}}}}
.mw-form{{background:var(--sand);border-radius:22px;padding:24px}}
.mw-l{{display:block;font-weight:700;font-size:14.5px;margin:16px 0 8px}}.mw-l:first-child{{margin-top:0}}
.seg{{display:flex;flex-wrap:wrap;gap:6px}}
.seg button{{min-height:42px;border:1.5px solid #D5E0DE;background:#fff;border-radius:999px;padding:6px 16px;font:700 14px inherit;color:var(--ink);cursor:pointer}}
.seg button[aria-pressed=true]{{background:var(--main);border-color:var(--main);color:#fff}}
.mw-min{{margin-top:14px;background:#fff;border-radius:14px;padding:12px 16px;font-weight:700;color:var(--main)}}
.mw-min b{{font:800 24px "Be Vietnam Pro",sans-serif}}
textarea{{width:100%;border:1.5px solid #D5E0DE;border-radius:14px;padding:12px;font:15px/1.6 "Be Vietnam Pro","Noto Sans JP",monospace;background:#fff}}
.mw-hint{{font-size:13px;color:var(--mute);margin:8px 0 0}}
.mw-btns{{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}}
.mw-btns .btn{{border:0;cursor:pointer;min-height:44px;font-family:inherit}}.mw-btns .btn-line{{border:1.5px solid var(--main)}}
.mw-sum{{border-radius:18px;padding:18px 20px;margin-bottom:14px;background:var(--soft);font-weight:700}}
.mw-sum.ng{{background:#FBE6E1;color:#8A2C18}}.mw-sum.ok{{background:#E3F2EC;color:#1E6B4E}}
.mw-sum big{{font:800 28px "Be Vietnam Pro",sans-serif}}
.mw-table{{width:100%;border-collapse:collapse;font-size:14.5px;background:#fff}}
.mw-table th{{background:var(--mint);text-align:left;padding:8px 10px}}
.mw-table td{{border-top:1px solid var(--line);padding:8px 10px}}
.mw-table td.n{{text-align:right;font-family:"Be Vietnam Pro",sans-serif}}
.mw-table tr.bad td{{background:#FFF4F1}}
.mw-note{{margin-top:18px;background:var(--soft);border-radius:16px;padding:16px 20px;font-size:13.5px;color:var(--mute)}}
.mw-note b{{color:var(--ink);font-size:14.5px}}.mw-note ul{{margin:8px 0 0;padding-left:1.2em}}
</style>
<script>
(function(){{
var MW={data};
var S={{y:'2027',r:'I',k:'m'}};var last=[];
function L(){{return window.HRLang?HRLang.get():'ja'}}
function tx(j,v){{return L()==='vi'?v:j}}
function fmt(n){{return Math.round(n).toLocaleString(L()==='vi'?'vi-VN':'ja-JP')}}
function min(){{return MW[S.y][S.r][S.k==='m'?0:1]}}
function seg(id,key){{document.getElementById(id).addEventListener('click',function(e){{var b=e.target.closest('button');if(!b)return;S[key]=b.dataset.v;this.querySelectorAll('button').forEach(function(x){{x.setAttribute('aria-pressed',x===b)}});draw()}})}}
seg('mwYear','y');seg('mwReg','r');seg('mwType','k');
function parse(){{var out=[];document.getElementById('mwIn').value.split(/\n/).forEach(function(line){{line=line.trim();if(!line)return;var parts=line.split(/\t|,|;/);var m=line.match(/(\d[\d.,\s]*\d|\d)\s*$/);if(!m)return;var w=parseInt(m[1].replace(/[^\d]/g,''),10);if(!w)return;var name=parts.length>1?parts.slice(0,-1).join(' ').trim():line.slice(0,m.index).trim();out.push({{name:name||'—',w:w}})}});return out}}
function draw(){{
 var mm=min();
 document.getElementById('mwMin').innerHTML=tx('比べる最低賃金：','Mức tối thiểu so sánh: ')+'<b>'+fmt(mm)+'</b> '+tx(S.k==='m'?'ドン／月':'ドン／時','đồng/'+(S.k==='m'?'tháng':'giờ'));
 var rows=last.map(function(x,i){{var d=x.w-mm;return {{i:i+1,name:x.name,w:x.w,ok:d>=0,d:d}}}});
 var bad=rows.filter(function(r){{return !r.ok}});
 var sum=document.getElementById('mwSum');
 if(!rows.length){{sum.className='mw-sum';sum.textContent=tx('左に賃金を入れて「チェックする」を押してください。','Nhập lương bên trái rồi bấm “Kiểm tra”.');}}
 else if(bad.length){{sum.className='mw-sum ng';sum.innerHTML='<big>'+bad.length+'</big> / '+rows.length+tx(' 人が最低賃金を下回っています。不足の合計は'+(S.k==='m'?'月 ':'1時間あたり '),' người thấp hơn mức tối thiểu. Tổng phần thiếu '+(S.k==='m'?'mỗi tháng ':'mỗi giờ '))+fmt(bad.reduce(function(a,r){{return a-r.d}},0))+tx(' ドンです。',' đồng.');}}
 else{{sum.className='mw-sum ok';sum.innerHTML='<big>'+rows.length+'</big>'+tx(' 人全員が最低賃金以上です。',' người đều đạt mức tối thiểu trở lên.');}}
 document.getElementById('mwRows').innerHTML=rows.map(function(r){{var n=document.createElement('span');n.textContent=r.name;return '<tr class="'+(r.ok?'':'bad')+'"><td>'+r.i+'</td><td>'+n.innerHTML+'</td><td class="n">'+fmt(r.w)+'</td><td class="n">'+fmt(mm)+'</td><td>'+(r.ok?'<span class="badge b-ok">OK</span>':'<span class="badge b-warn">'+tx('不足 ','Thiếu ')+fmt(-r.d)+'</span>')+'</td></tr>'}}).join('');
 document.getElementById('mwCsv').hidden=!rows.length;document.getElementById('mwTblW').hidden=!rows.length;
}}
document.getElementById('mwRun').addEventListener('click',function(){{last=parse();draw()}});
document.getElementById('mwSample').addEventListener('click',function(){{document.getElementById('mwIn').value='Nguyen Van A\t5800000\nTran Thi B\t5500000\nLe Van C\t6200000\nPham Thi D\t5650000';last=parse();draw()}});
document.getElementById('mwCsv').addEventListener('click',function(){{var mm=min();var lines=[['#','name','wage','minimum','result','shortfall'].join(',')].concat(last.map(function(x,i){{var d=x.w-mm;return [i+1,'"'+x.name.replace(/"/g,'""')+'"',x.w,mm,d>=0?'OK':'NG',d>=0?0:-d].join(',')}}));var b=new Blob(['\ufeff'+lines.join('\n')],{{type:'text/csv'}});var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='minimum-wage-check.csv';document.body.appendChild(a);a.click();a.remove()}});
document.addEventListener('langchange',draw);document.addEventListener('DOMContentLoaded',draw);
}})();
</script>"""
    return page("最低賃金チェック", "Kiểm tra lương tối thiểu", body, "tools/minwage/index.html",
                "社員の賃金の一覧を貼り付けると、ベトナムの地域別最低賃金（2026年・2027年）を下回る人が分かります。",
                "Dán danh sách lương để biết ai thấp hơn mức lương tối thiểu vùng tại Việt Nam (2026, 2027).")


HAND_MARK = re.compile(r"<!--hrlang-->.*?<!--/hrlang-->", re.S)


def scope_css(css, scope=".ht"):
    """手作りツールのCSSを、ツールの中（.ht）だけに効くようにする。
    body・:root は .ht に、header は .tool-head に、main は [data-m] に置き換える"""
    out, i, n = [], 0, len(css)
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    n = len(css)
    def fix(sel):
        parts = []
        for x in sel.split(","):
            x = x.strip()
            if not x:
                continue
            x = re.sub(r"(?<![\w.#-])header(?![\w-])", ".tool-head", x)
            x = re.sub(r"(?<![\w.#-])main(?![\w-])", "[data-m]", x)
            m = re.match(r"^(html(?:\[[^\]]*\])?\s*)?(body|:root)?(.*)$", x)
            pre, root, rest = (m.group(1) or ""), m.group(2), m.group(3)
            if root:
                parts.append(f"{pre}{scope}{rest}")
            elif pre:
                parts.append(f"{pre}{scope} {rest.strip()}")
            else:
                parts.append(f"{scope} {x}")
        return ",".join(parts)
    while i < n:
        j = css.find("{", i)
        if j < 0:
            break
        sel = css[i:j].strip()
        if sel.startswith("@media") or sel.startswith("@supports"):
            depth, k = 1, j + 1
            while k < n and depth:
                depth += {"{": 1, "}": -1}.get(css[k], 0)
                k += 1
            out.append(sel + "{" + scope_css(css[j + 1:k - 1], scope) + "}")
            i = k
            continue
        k = css.find("}", j)
        body = css[j + 1:k]
        if sel.startswith("@"):
            if sel.startswith("@keyframes") or sel.startswith("@font-face"):
                depth, k = 1, j + 1
                while k < n and depth:
                    depth += {"{": 1, "}": -1}.get(css[k], 0)
                    k += 1
                out.append(css[i:k])
                i = k
                continue
        out.append(fix(sel) + "{" + body + "}")
        i = k + 1
    return "\n".join(out)


TOOL_LEADS = {  # ツールのページの説明（検索・共有用）
    "calc": ("手取り・残業代・退職手当・最低賃金を、ベトナムの最新の法令で計算します。", "Tính thực nhận, làm thêm giờ, trợ cấp thôi việc, lương tối thiểu theo quy định mới nhất của Việt Nam."),
    "reports": ("年末〜1月の行政報告について、会社の数字を1回入れると、報告ごとに写す数字と提出の方法がわかります。", "Với các báo cáo hành chính cuối năm – tháng 1, nhập số liệu DN một lần để biết số cần ghi và cách nộp từng báo cáo."),
    "docs": ("項目を入れるだけで、日越を並べた社内書類ができます。", "Chỉ cần nhập thông tin để tạo văn bản song ngữ Nhật–Việt."),
}


def hand_tool(name):
    """手で作ったツール（tools_src/<name>.html）を、サイト共通のヘッダー・フッター（page()）の中に入れて書き出す。
    ツールのCSSは .ht の中だけに効くようにし、ツール自身の言語ボタンは隠す（言語はURLで切り替える）"""
    raw = (ROOT / "tools_src" / f"{name}.html").read_text(encoding="utf-8")
    head, body = raw.split("<body", 1)
    body = body.split(">", 1)[1].rsplit("</body>", 1)[0]
    styles = re.findall(r"<style[^>]*>(.*?)</style>", raw, flags=re.S)
    links = [l for l in re.findall(r"<link[^>]+>", head) if "fonts.googleapis.com/css2" in l and "Tinos" in l]
    body = re.sub(r"<style[^>]*>.*?</style>", "", body, flags=re.S)
    body = re.sub(r'^\s*<div style="background:#336666;padding:8px 16px[^"]*">.*?</div>', "", body, count=1, flags=re.S)
    body = re.sub(r"<header>", '<div class="tool-head">', body, count=1).replace("</header>", "</div>", 1)
    body = re.sub(r"(<h1[ >])", f'<div class="kicker">{TOOL_KICKER[name]}</div>' + r"\1", body, count=1)
    body = re.sub(r"<main([^>]*)>", r"<div data-m\1>", body, count=1).replace("</main>", "</div>", 1)
    css = scope_css("\n".join(styles))
    path = f"tools/{name}/index.html"
    for lang in LANGS:
        global LANG
        LANG = lang
        pre = (f'<script>document.documentElement.lang="{lang}";'
               f'try{{localStorage.setItem("dg-lang","{lang}");localStorage.setItem("rep26-lang","{lang}")}}catch(e){{}}</script>')
        tail = ('<script>addEventListener("load",function(){setTimeout(function(){try{'
                f'if(typeof setLang26==="function")setLang26("{lang}");else if(typeof setLang==="function")setLang("{lang}")'
                '}catch(e){}},0)})</script>')
        extra = "".join(links) + f"<style>{css}</style>" + pre
        ttl = TOOL_TITLES[name]
        html = page(ttl[0], ttl[1], f'<div class="ht ht-{name}">{body}</div>{tail}', path, *TOOL_LEADS[name], head_extra=extra)
        dest = (SITE / "ja" / path) if lang == "ja" else (SITE / path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html, encoding="utf-8")
    LANG = LANGS[0]


def sitemap(paths):
    """検索エンジン向けの一覧。各ページに日越の対応（hreflang）を付ける"""
    rows = []
    for path in paths:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{abs_url(l, path)}"/>' for l in LANGS)
        for lang in LANGS:
            rows.append(f"<url><loc>{abs_url(lang, path)}</loc>{alts}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")


# ---------- 新法令速報（/updates/） ----------
# 法令DBの「確定」データから作り、人が承認したもの（approved: true）だけを載せる。図解・SNSは作らない。
UPD = ROOT / "content" / "updates"


CLS_T = ' class="t"'
CLS_SUB = ' class="sub"'


def load_updates():
    out = []
    for f in sorted(UPD.glob("*.json")) if UPD.exists() else []:
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("approved") is True or INCLUDE_DRAFTS:
            out.append(d)
    return sorted(out, key=lambda d: d.get("effective", ""), reverse=True)


def dfmt(s):
    """2027-01-01 → 日本語 2027/1/1、ベトナム語 01/01/2027"""
    if not s or len(s) != 10 or s[4] != "-":
        return s or "—"
    y, m, d = s.split("-")
    return f"{y}/{int(m)}/{int(d)}" if LANG == "ja" else f"{d}/{m}/{y}"


def upd_badges(d):
    out = f'<span class="badge b-upd">{t("新法令速報", "Tin nhanh luật mới")}</span>'
    imp = {"対応必須": ("対応必須", "Bắt buộc thực hiện", "warn"), "要確認": ("要確認", "Cần kiểm tra", "mute"), "参考": ("参考", "Tham khảo", "mute")}.get(d.get("impact"), ("要確認", "Cần kiểm tra", "mute"))
    out += badge(*imp)
    if d.get("visual"):
        out += f'<span class="badge b-fig">{t("図解つき", "Có hình minh họa")}</span>'
    if d.get("effective", "") > TODAY:
        out += f'<span class="badge b-soon">{t("これから施行", "Sắp có hiệu lực")}</span>'
    if d.get("approved") is not True:
        out += badge("下書き（確認中）", "Bản nháp (đang kiểm tra)", "warn")
    return out


def update_card(d, up=""):
    slug = d.get("hub_slug", "")
    return (f'<a class="upd-card" href="{up}updates/{E(d["id"])}.html">'
            f'<img class="ticon" src="{up}{A()}assets/icons/topic-{slug}.svg" width="52" height="52" alt="">'
            f'<div class="b"><div class="bd">{upd_badges(d)}</div>{t(d["title_ja"], d["title_vi"], "div", CLS_T)}'
            f'<div class="m">{t("施行 ", "Hiệu lực ")}{dfmt(d.get("effective"))}　{E(d.get("law_no", ""))}</div></div></a>')


def update_page(d, topics):
    slug = d.get("hub_slug", "")
    hub = topics.get(slug)
    fj, fv = as_list(d.get("facts_ja")), as_list(d.get("facts_vi"))
    tj, tv = as_list(d.get("todo_ja")), as_list(d.get("todo_vi"))
    facts = "".join(t(a, fv[i] if i < len(fv) else a, "li") for i, a in enumerate(fj))
    todos = "".join(t(a, tv[i] if i < len(tv) else a, "li") for i, a in enumerate(tj))
    srcs = "".join(f'<li><a href="{E(u)}" rel="noopener">{E(u)}</a></li>' for u in as_list(d.get("sources")))
    # 図解（影響の大きい法令だけ）。画像は pipeline/visuals/figures.py で作って site/assets/figures に置く
    fig_html = ""
    fig = d.get("figure_vi") if LANG == "vi" else d.get("figure")
    if fig and fig.get("rows"):
        fname = f'{d["id"]}-{LANG}-wide.png'
        if (SITE / "assets" / "figures" / fname).exists():
            fig_html += f'<figure class="fig-img"><img src="../{A()}assets/figures/{fname}" alt="{E(d.get("title_" + LANG, ""))}" width="1200" height="630" loading="lazy"></figure>'
        rows = fig["rows"]
        fig_html += ("<table><thead><tr>" + "".join(f"<th>{E(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>"
                     + "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in r) + "</tr>" for r in rows[1:]) + "</tbody></table>")
    art = next((x for x in ARTICLES if x.get("id") == d.get("law_id")), None)
    art_html = (f'<h2>{t("図解でくわしく", "Xem giải thích bằng hình")}</h2><div class="upd-list">{article_card(art, "../")}</div>' if art else "")
    hub_html = ""
    if hub:
        hub_html = (f'<h2>{t("このテーマのいまのルール", "Quy định hiện hành của chủ đề")}</h2>'
                    f'<a class="tile g-{HUB.get(slug, (0,) * 5)[4]}" href="../topics/{slug}.html">{topic_icon(slug, "../", 56)}'
                    f'<span class="tx">{t(hub["title_ja"], hub["title_vi"], "b")}{t("いまの結論・会社がやること・改正の履歴", "Kết luận hiện tại · việc cần làm · lịch sử sửa đổi", "small")}</span><span class="go">›</span></a>')
    body = f"""<div class="page-head"><div class="wrap">
<div class="crumbs"><a href="../index.html">{t("トップ", "Trang chủ")}</a> › <a href="index.html">{t("最新の法令", "Pháp luật mới")}</a></div>
<div style="display:flex;gap:6px;flex-wrap:wrap">{upd_badges(d)}</div>
{t(d["title_ja"], d["title_vi"], "h1")}
</div></div>
<div class="wrap"><article class="post upd">
<table class="upd-key"><tbody>
<tr><th>{t("文書番号", "Số hiệu")}</th><td>{E(d.get("law_no", ""))}</td></tr>
<tr><th>{t("公布日", "Ngày ban hành")}</th><td>{dfmt(d.get("issued"))}</td></tr>
<tr><th>{t("施行日", "Ngày hiệu lực")}</th><td><b>{dfmt(d.get("effective"))}</b></td></tr>
<tr><th>{t("置き換え・関係", "Thay thế / liên quan")}</th><td>{t(d.get("replaces_ja", "—"), d.get("replaces_vi", "—"))}</td></tr>
</tbody></table>
{t(d["lead_ja"], d["lead_vi"], "p", ' class="lead"')}
{fig_html}
<h2>{t("変更の要点", "Điểm thay đổi")}</h2>
<ul class="facts">{facts}</ul>
<h2>{t("会社がやること", "Doanh nghiệp cần làm")}</h2>
<ul class="todo">{todos}</ul>
{art_html}
{hub_html}
<details class="src-box"><summary>{t("出典を見る", "Xem nguồn")}<span class="cnt">{len(as_list(d.get("sources")))}</span></summary><ul class="srcs">{srcs}</ul></details>
<p class="note">{t(d.get("disclaimer_ja", ""), d.get("disclaimer_vi", ""))}<br>
{t("データの確認日 ", "Ngày kiểm tra dữ liệu ")}{dfmt(d.get("data_checked"))} ／ {t("担当者の確認 ", "Người phụ trách kiểm tra ")}{dfmt(d.get("reviewed_at"))}</p>
</article></div>"""
    return page(d["title_ja"], d["title_vi"], body, f'updates/{d["id"]}.html', d["lead_ja"], d["lead_vi"])


def updates_index_page(ups):
    soon = [d for d in ups if d.get("effective", "") > TODAY]
    done = [d for d in ups if d.get("effective", "") <= TODAY]
    soon.sort(key=lambda d: d.get("effective", ""))
    sec = lambda ja, vi, lst: (f'<h2>{t(ja, vi)}<span class="cnt-n">{len(lst)}</span></h2><div class="upd-list">' + "".join(update_card(d, "../") for d in lst) + '</div>') if lst else ""
    body = (f'<div class="page-head"><div class="wrap"><div class="ph-row"><div><div class="kicker">UPDATES</div>{t("最新の法令（新法令速報）", "Pháp luật mới (tin nhanh)", "h1")}'
            f'{t("2025年7月1日以降に施行された、またはこれから施行される、会社の人事に関係する法令です。担当者が原文と照らして確認したものだけを載せています。", "Các văn bản liên quan đến nhân sự doanh nghiệp có hiệu lực từ 01/7/2025 hoặc sắp có hiệu lực. Chỉ đăng những văn bản đã được người phụ trách đối chiếu với văn bản gốc.", "p", CLS_SUB)}</div>'
            f'<img class="ph-ill" src="../{A()}assets/illust/hub-now.svg" alt=""></div></div></div>'
            f'<section class="pad"><div class="wrap">'
            + sec("これから施行される法令", "Sắp có hiệu lực", soon)
            + sec("施行済みの法令（新しい順）", "Đã có hiệu lực (mới nhất trước)", done)
            + f'<p class="back"><a href="../articles/index.html">{t("実務の解説はこちら →", "Hướng dẫn thực hành →")}</a></p>'
            f'<p class="note">{t("公開されている法令をもとにした一般的な案内で、法的助言ではありません。最終的な判断と責任は利用する会社にあります。", "Hướng dẫn chung dựa trên văn bản pháp luật đã công bố, không phải tư vấn pháp lý. Quyết định và trách nhiệm cuối cùng thuộc về doanh nghiệp sử dụng.")}<br>{t("最終更新 " + UPDATED, "Cập nhật " + UPDATED)}</p>'
            f'</div></section>')
    return page("最新の法令（新法令速報）", "Pháp luật mới (tin nhanh)", body, "updates/index.html",
                "ベトナムの人事に関係する新しい法令の速報。施行日・変更の要点・会社がやることを日越でまとめています。",
                "Tin nhanh văn bản pháp luật mới liên quan đến nhân sự tại Việt Nam: ngày hiệu lực, điểm thay đổi, việc doanh nghiệp cần làm.")


# ---------- 自社チェック（ヒアリングシート）と結果 ----------
# 回答はブラウザの中（sessionStorage）だけで使い、サーバーには送らない。個人の情報は聞かない。
# 結果の中身（やること・ポイント・絵）は各テーマのデータから作るので、テーマを更新すると結果も変わる。
CHECK_Q = [
    ("region", "勤務地の地域（最低賃金の地域）", "Vùng nơi làm việc (vùng lương tối thiểu)", "coin-up",
     [("I", "第1地域", "Vùng I"), ("II", "第2地域", "Vùng II"), ("III", "第3地域", "Vùng III"), ("IV", "第4地域", "Vùng IV"), ("x", "わからない", "Không rõ")]),
    ("size", "従業員の人数", "Số lượng người lao động", "people",
     [("s1", "1〜9人", "1–9 người"), ("s10", "10〜49人", "10–49 người"), ("s50", "50〜199人", "50–199 người"), ("s200", "200人以上", "Từ 200 người")]),
    ("sme", "中小企業に当たりますか", "Doanh nghiệp có thuộc DN nhỏ và vừa không", "person-check",
     [("y", "当たる", "Có"), ("n", "当たらない", "Không"), ("x", "わからない", "Không rõ")]),
    ("foreign", "外国人の従業員（駐在員など）がいますか", "Có người lao động nước ngoài (chuyên gia…) không", "globe",
     [("y", "いる", "Có"), ("n", "いない", "Không")]),
    ("ot", "残業はありますか", "Có làm thêm giờ không", "clock",
     [("n", "ほとんどない", "Hầu như không"), ("y", "ある", "Có"), ("over", "年200時間を超えそうな人がいる", "Có người có thể vượt 200 giờ/năm")]),
    ("night", "22時〜翌6時に働く人がいますか", "Có người làm việc từ 22h đến 6h không", "sun",
     [("y", "いる", "Có"), ("n", "いない", "Không")]),
    ("holiday", "祝日・テトにも働く人がいますか", "Có người làm việc vào ngày lễ, Tết không", "calendar",
     [("y", "いる", "Có"), ("n", "いない", "Không")]),
    ("hire", "採用で試用期間や有期の契約を使いますか", "Có dùng thử việc hoặc hợp đồng xác định thời hạn không", "doc-edit",
     [("y", "使う", "Có"), ("n", "使わない", "Không")]),
    ("leave", "1年以内に退職する人が出そうですか", "Trong 1 năm tới có thể có người nghỉ việc không", "send",
     [("y", "出そう", "Có thể có"), ("n", "予定はない", "Không có dự kiến")]),
    ("site", "工場・建設・倉庫など、現場の作業がありますか", "Có công việc tại hiện trường (nhà máy, xây dựng, kho…) không", "training",
     [("y", "ある", "Có"), ("n", "ない（事務所だけ）", "Không (chỉ văn phòng)")]),
]
CHECK_SAMPLE = {"region": "I", "size": "s50", "sme": "x", "foreign": "y", "ot": "over", "night": "y",
                "holiday": "y", "hire": "y", "leave": "y", "site": "y"}


def check_page():
    qs = ""
    for i, (k, qja, qvi, icon, opts) in enumerate(CHECK_Q):
        os_ = "".join(f'<label class="opt"><input type="radio" name="{k}" value="{v}" required><span>{t(a, b)}</span></label>' for v, a, b in opts)
        qs += (f'<fieldset class="q"><legend><span class="qn">{i + 1}</span><img src="../../{A()}assets/icons/act-{icon}.svg" width="44" height="44" alt="">'
               f'{t(qja, qvi)}</legend><div class="opts">{os_}</div>{reg_help("../../") if k == "region" else ""}</fieldset>')
    body = f"""<div class="page-head"><div class="wrap"><div class="ph-row"><div><div class="kicker">SELF CHECK</div>
{t("自社チェック：うちの会社が見るべき法令は？", "Tự kiểm tra: công ty tôi cần xem luật nào?", "h1")}
{t("10個の質問に答えると、自社に関係するテーマと、会社がやることの一覧が出ます。3分ほどで終わります。", "Trả lời 10 câu hỏi để xem các chủ đề liên quan và danh sách việc doanh nghiệp cần làm. Khoảng 3 phút.", "p", ' class="sub"')}
</div><img class="ph-ill" src="../../{A()}assets/illust/hub-todo.svg" alt=""></div></div></div>
<section class="pad"><div class="wrap">
<div class="safe">{t("会社名や個人の名前は聞きません。答えはこのブラウザの中だけで使い、SPACE Aには送られません。", "Chúng tôi không hỏi tên công ty hay tên cá nhân. Câu trả lời chỉ dùng trong trình duyệt này, không gửi cho SPACE A.")}</div>
<form id="ck" class="ck">{qs}
<div class="ck-go"><span class="ck-prog" id="ckProg" aria-live="polite"></span><button type="submit" class="btn btn-main">{t("結果を見る", "Xem kết quả")}</button>
<a href="result.html?sample=1">{t("先にサンプルの結果を見る →", "Xem kết quả mẫu trước →")}</a></div>
<p class="ck-err" id="ckErr" hidden>{t("まだ答えていない質問があります。", "Còn câu hỏi chưa trả lời.")}</p>
</form>
<p class="note">{t("公開されている法令をもとにした一般的な案内で、法的助言ではありません。最終的な判断と責任は利用する会社にあります。", "Hướng dẫn chung dựa trên văn bản pháp luật đã công bố, không phải tư vấn pháp lý. Quyết định và trách nhiệm cuối cùng thuộc về doanh nghiệp sử dụng.")}<br>{t("最終更新 " + UPDATED, "Cập nhật " + UPDATED)}</p>
</div></section>
<script>
(function(){{
  var f=document.getElementById('ck'), keys={json.dumps([q[0] for q in CHECK_Q])};
  try{{var old=JSON.parse(sessionStorage.getItem('spacea_check')||'null');
    if(old) keys.forEach(function(k){{var r=f.querySelector('input[name="'+k+'"][value="'+old[k]+'"]'); if(r) r.checked=true;}});}}catch(e){{}}
  var J=document.documentElement.lang==='ja';
  function prog(){{var n=keys.filter(function(k){{return f.querySelector('input[name="'+k+'"]:checked');}}).length;
    var el=document.getElementById('ckProg'); el.textContent=(J?'回答 ':'Đã trả lời ')+n+' / '+keys.length; el.className='ck-prog'+(n===keys.length?' done':'');
    if(n===keys.length) document.getElementById('ckErr').hidden=true;}}
  f.addEventListener('change',prog); prog();
  f.addEventListener('submit',function(e){{
    e.preventDefault(); var a={{}}, miss=false;
    keys.forEach(function(k){{var r=f.querySelector('input[name="'+k+'"]:checked'); if(r) a[k]=r.value; else miss=true;}});
    if(miss){{document.getElementById('ckErr').hidden=false;
      var first=keys.filter(function(k){{return !f.querySelector('input[name="'+k+'"]:checked');}})[0];
      var q=f.querySelector('input[name="'+first+'"]'); if(q) q.closest('fieldset').scrollIntoView({{behavior:'smooth',block:'center'}}); return;}}
    try{{sessionStorage.setItem('spacea_check',JSON.stringify(a));}}catch(e){{}}
    location.href='result.html';
  }});
}})();
</script>"""
    return page("自社チェック（見るべき法令がわかる）", "Tự kiểm tra (biết cần xem luật nào)", body, "tools/check/index.html",
                "10個の質問に答えると、ベトナムの労働法令のうち自社に関係するテーマと、会社がやることがわかります。",
                "Trả lời 10 câu hỏi để biết chủ đề luật lao động Việt Nam liên quan và việc doanh nghiệp cần làm.")


def check_result_page(topics):
    L = lambda ja, vi: ja if LANG == "ja" else vi
    tp = {}
    for k, d in topics.items():
        if d.get("approved") is not True:
            continue
        tp[k] = {"name": L(d["title_ja"], d["title_vi"]), "group": HUB.get(k, (0,) * 5)[4],
                 "points": [{"icon": p["icon"], "v": L(p["value_ja"], p["value_vi"]), "l": L(p["label_ja"], p["label_vi"])} for p in d.get("points") or []],
                 "todo": [L(a, (d.get("todo_vi") or [])[i] if i < len(d.get("todo_vi") or []) else a) for i, a in enumerate(d.get("todo_ja") or [])],
                 "icons": d.get("todo_icons") or [], "checked": d.get("data_checked", "")}
    # 当てはまる条件（JSの式で書く）→ テーマ・優先度・理由。理由の文はテーマのページにある事実だけを使う
    rules = [
        ("minimum-wage", "true", "now", L("2027年1月1日から最低賃金が上がります。労働契約で働く全従業員が対象です。", "Từ 01/01/2027 lương tối thiểu tăng. Áp dụng cho mọi người làm việc theo hợp đồng lao động.")),
        ("reports", "true", "now", L("労働衛生・労働災害の報告は1月10日より前です（労災がゼロでも必要）。", "Báo cáo y tế lao động, tai nạn lao động trước ngày 10/01 (kể cả không có tai nạn).")),
        ("social-insurance", "true", "now", L("保険料は毎月、翌月の末日までに納めます。遅れると罰金と延滞金があります。", "Đóng bảo hiểm hằng tháng, chậm nhất cuối tháng sau. Chậm sẽ bị phạt và tính lãi.")),
        ("working-hours", "a.ot==='over'", "now", L("年200時間を超える残業は、始めてから15日以内に届け出ます。", "Làm thêm vượt 200 giờ/năm phải thông báo trong 15 ngày kể từ khi bắt đầu.")),
        ("working-hours", "a.ot==='y'", "soon", L("残業は月40時間・年200時間が上限で、毎回本人の同意が必要です。", "Làm thêm tối đa 40 giờ/tháng, 200 giờ/năm và phải có sự đồng ý mỗi lần.")),
        ("leave", "true", "soon", L("2027年3月1日から祝日・テトが年13日になります。休日カレンダーの見直しが必要です。", "Từ 01/3/2027 nghỉ lễ, Tết là 13 ngày/năm. Cần xem lại lịch nghỉ.")),
        ("wages", "a.night==='y'||a.holiday==='y'||a.ot!=='n'", "soon", L("残業・深夜・祝日に働く分の割増（150〜300%、深夜＋30%）の計算を確かめます。", "Kiểm tra cách tính tiền làm thêm, ban đêm, ngày lễ (150–300%, ban đêm +30%).")),
        ("safety", "a.site==='y'", "soon", L("現場の作業があります。2027年3月1日から労働安全衛生法の改正が施行されます。", "Có công việc hiện trường. Luật ATVSLĐ sửa đổi có hiệu lực từ 01/3/2027.")),
        ("pit", "true", "soon", L("年末調整（会社が代行）は翌年3月31日までです。控除と税率表も新しくなっています。", "Quyết toán thuế (DN làm thay) trước 31/3 năm sau. Mức giảm trừ và biểu thuế đã thay đổi.")),
        ("foreign-workers", "a.foreign==='y'", "soon", L("外国人の従業員がいます。就労を始める前に労働許可を取り、期限前に延長します。", "Có người lao động nước ngoài. Phải có giấy phép trước khi làm việc và gia hạn trước khi hết hạn.")),
        ("work-rules", "a.size!=='s1'", "check", L("従業員10人以上の会社は、書面の就業規則を作って登録します。", "DN từ 10 người phải có nội quy bằng văn bản và đăng ký.")),
        ("labor-contract", "a.hire==='y'", "check", L("試用期間の上限と、試用中の賃金（85%以上）を確かめます。", "Kiểm tra thời gian thử việc tối đa và lương thử việc (≥ 85%).")),
        ("termination", "a.leave==='y'||a.hire==='y'", "check", L("退職の予告期間と退職手当（12か月以上働いた人）を確かめます。", "Kiểm tra thời hạn báo trước và trợ cấp thôi việc (làm từ 12 tháng).")),
        ("personal-data", "a.sme!=='y'", "check", L("中小企業に当たらない（またはわからない）場合、データ保護の担当（DPO）を決める必要があります。", "Nếu không phải (hoặc không rõ) DNNVV, cần chỉ định người phụ trách bảo vệ dữ liệu (DPO).")),
        ("personal-data", "a.sme==='y'", "check", L("従業員・応募者の個人データを扱います。DPOは中小企業なら2031年1月まで猶予があります。", "DN xử lý dữ liệu cá nhân của NLĐ, ứng viên. DNNVV được lùi chỉ định DPO đến 01/2031.")),
        ("trade-union", "true", "check", L("組合がなくても、組合費（社会保険の算定給与総額の2%）を納めます。", "Dù chưa có công đoàn vẫn phải đóng kinh phí (2% quỹ lương đóng BHXH).")),
        ("safety", "a.site!=='y'", "check", L("事務所だけでも、半期の労働衛生・労災の報告は必要です。", "Dù chỉ có văn phòng vẫn phải báo cáo y tế lao động, tai nạn 6 tháng.")),
        ("penalties", "true", "check", L("違反したときの罰金は、会社は個人の額の2倍です。", "Mức phạt đối với tổ chức gấp đôi cá nhân.")),
    ]
    rules = [r for r in rules if r[0] in tp]
    deadlines = [("2027-01-01", L("新しい最低賃金の開始", "Áp dụng lương tối thiểu mới"), "minimum-wage", "true"),
                 ("2027-01-10", L("労働衛生・労災の報告（この日より前に）", "Báo cáo y tế lao động, tai nạn (trước ngày này)"), "reports", "true"),
                 ("2027-03-01", L("祝日・テトが年13日に／労働安全衛生法の改正", "Nghỉ lễ 13 ngày/năm · Luật ATVSLĐ sửa đổi"), "leave", "true"),
                 ("2027-03-31", L("個人所得税の年末調整（会社が代行）", "Quyết toán thuế TNCN (DN làm thay)"), "pit", "true"),
                 ("2027-06-05", L("労働者の使用状況の報告（この日より前に）", "Báo cáo tình hình sử dụng lao động (trước ngày này)"), "reports", "true")]
    labels = {k: {v: L(a, b) for v, a, b in opts} for k, _, _, _, opts in CHECK_Q}
    qnames = {k: L(qja, qvi) for k, qja, qvi, _, _ in CHECK_Q}
    pri = {"now": L("今すぐ", "Làm ngay"), "soon": L("期限までに", "Trước hạn"), "check": L("確認しておく", "Nên kiểm tra")}
    T = {"sample": L("これはサンプルの結果です（第1地域・50〜199人・外国人あり・現場作業ありの会社の例）。", "Đây là kết quả mẫu (ví dụ DN vùng I, 50–199 người, có người nước ngoài, có công việc hiện trường)."),
         "count": L("見るべきテーマ", "Chủ đề cần xem"), "more": L("詳しく見る", "Xem chi tiết"), "why": L("なぜ当てはまる？", "Vì sao áp dụng?"),
         "todo": L("会社がやること", "Doanh nghiệp cần làm"), "pts": L("ポイント", "Điểm chính"), "checked": L("データの確認日", "Ngày kiểm tra dữ liệu"),
         "past": L("期限を過ぎた予定は表示していません。", "Không hiển thị mốc đã qua."), "ok": L("済", "Xong")}
    data = json.dumps({"tp": tp, "rules": [[r[0], r[2], r[3]] for r in rules], "dl": [[d[0], d[1], d[2]] for d in deadlines],
                       "labels": labels, "q": qnames, "pri": pri, "T": T, "sample": CHECK_SAMPLE, "up": "../../" + A(), "lang": LANG}, ensure_ascii=False)
    conds = ",".join(f"function(a){{return {r[1]};}}" for r in rules)
    body = f"""<div class="page-head"><div class="wrap"><div class="ph-row"><div><div class="kicker">RESULT</div>
{t("自社チェックの結果", "Kết quả tự kiểm tra", "h1")}
{t("答えに合わせて、見るべきテーマを優先度の順に並べました。チェックを付けながら進めてください。", "Các chủ đề cần xem được xếp theo mức ưu tiên dựa trên câu trả lời. Hãy đánh dấu khi hoàn thành.", "p", ' class="sub"')}
</div><img class="ph-ill" src="../../{A()}assets/illust/hub-now.svg" alt=""></div></div></div>
<section class="pad"><div class="wrap">
<div class="sample-bar" id="rsSample" hidden></div>
<div class="rs-sum"><div class="rs-count"><b id="rsN">0</b><span>{t("見るべきテーマ", "Chủ đề cần xem")}</span></div><div class="rs-tags" id="rsTags"></div>
<div class="rs-act"><a class="btn btn-ghost" href="index.html">{t("答えを直す", "Sửa câu trả lời")}</a><button class="btn btn-ghost" type="button" onclick="window.print()">{t("印刷・PDFにする", "In / lưu PDF")}</button></div></div>
<h2>{t("これからの期限", "Các mốc sắp tới")}</h2>
<ol class="rs-tl" id="rsTl"></ol>
<p class="tnote" id="rsPast"></p>
<h2>{t("見るべきテーマと、会社がやること", "Chủ đề cần xem và việc doanh nghiệp cần làm")}</h2>
<div id="rsList"></div>
<p class="note">{t("この結果は、答えと公開されている法令をもとにした一般的な案内で、法的助言ではありません。当てはまるかどうかの最終的な判断と責任は利用する会社にあります。重要な判断の前には専門家にご確認ください。", "Kết quả là hướng dẫn chung dựa trên câu trả lời và văn bản pháp luật đã công bố, không phải tư vấn pháp lý. Quyết định cuối cùng và trách nhiệm thuộc về doanh nghiệp sử dụng. Vui lòng hỏi chuyên gia trước khi quyết định quan trọng.")}<br>
{t("根拠：各テーマのページに載せている法令と出典（データの確認日つき）。答えはこのブラウザの中だけで使い、送信・保存しません。", "Căn cứ: văn bản và nguồn trên trang từng chủ đề (có ngày kiểm tra). Câu trả lời chỉ dùng trong trình duyệt này, không gửi hay lưu.")}<br>{t("最終更新 " + UPDATED, "Cập nhật " + UPDATED)}</p>
</div></section>
<script>
(function(){{
var D={data}, C=[{conds}];
function el(tag,cls,txt){{var e=document.createElement(tag); if(cls)e.className=cls; if(txt!=null)e.textContent=txt; return e;}}
function img(src,s){{var i=document.createElement('img'); i.src=src; i.width=s; i.height=s; i.alt=''; return i;}}
var a=null, sample=/[?&]sample=1/.test(location.search);
if(!sample){{try{{a=JSON.parse(sessionStorage.getItem('spacea_check')||'null');}}catch(e){{}}}}
if(!a){{a=D.sample; var sb=document.getElementById('rsSample'); sb.hidden=false; sb.textContent=D.T.sample;}}
// 条件のタグ
var tg=document.getElementById('rsTags');
Object.keys(D.q).forEach(function(k){{ if(a[k]&&D.labels[k][a[k]]) tg.appendChild(el('span','tag',D.q[k]+'：'+D.labels[k][a[k]])); }});
// 当てはまるテーマ（同じテーマは優先度の高いものを残し、理由はまとめる）
var order={{now:0,soon:1,check:2}}, hit={{}};
D.rules.forEach(function(r,i){{ var ok=false; try{{ok=C[i](a);}}catch(e){{}}
  if(!ok) return; var h=hit[r[0]];
  if(!h) hit[r[0]]={{id:r[0],p:r[1],why:[r[2]]}}; else {{ if(order[r[1]]<order[h.p]) h.p=r[1]; h.why.push(r[2]); }} }});
var list=Object.keys(hit).map(function(k){{return hit[k];}}).sort(function(x,y){{return order[x.p]-order[y.p];}});
document.getElementById('rsN').textContent=list.length;
// 期限
var today=new Date(); today.setHours(0,0,0,0); var tl=document.getElementById('rsTl'), past=0;
D.dl.forEach(function(d){{ if(!hit[d[2]]) return; var dt=new Date(d[0]+'T00:00:00'); if(dt<today){{past++;return;}}
  var li=el('li'); var days=Math.round((dt-today)/86400000);
  var ds=D.lang==='ja'?(dt.getFullYear()+'/'+(dt.getMonth()+1)+'/'+dt.getDate()):(dt.getDate()+'/'+(dt.getMonth()+1)+'/'+dt.getFullYear());
  li.appendChild(el('span','d',ds)); li.appendChild(el('b',null,d[1]));
  li.appendChild(el('span','left',(D.lang==='ja'?'あと':'còn ')+days+(D.lang==='ja'?'日':' ngày'))); if(days<=31) li.className='near'; tl.appendChild(li); }});
if(past) document.getElementById('rsPast').textContent=D.T.past;
// テーマのカード
var box=document.getElementById('rsList');
list.forEach(function(h){{ var tp=D.tp[h.id]; if(!tp) return;
  var c=el('article','rs-card g-'+tp.group); var hd=el('div','rs-hd');
  hd.appendChild(img(D.up+'assets/icons/topic-'+h.id+'.svg',56));
  var tt=el('div'); tt.appendChild(el('span','pri p-'+h.p,D.pri[h.p])); tt.appendChild(el('h3',null,tp.name)); hd.appendChild(tt);
  var more=el('a','more',D.T.more+' →'); more.href='../../topics/'+h.id+'.html'; hd.appendChild(more); c.appendChild(hd);
  var w=el('div','why'); w.appendChild(el('b',null,D.T.why)); h.why.forEach(function(x){{w.appendChild(el('p',null,x));}}); c.appendChild(w);
  if(tp.points.length){{ var pr=el('div','pts-row'); tp.points.forEach(function(p){{ var pt=el('div','pt'); pt.appendChild(img(D.up+'assets/icons/act-'+p.icon+'.svg',44));
    var dv=el('div'); dv.appendChild(el('b',null,p.v)); dv.appendChild(el('small',null,p.l)); pt.appendChild(dv); pr.appendChild(pt); }}); c.appendChild(pr); }}
  c.appendChild(el('div','rs-k',D.T.todo)); var ul=el('ul','rs-todo');
  tp.todo.forEach(function(x,i){{ var li=el('li'); var lb=el('label'); var cb=document.createElement('input'); cb.type='checkbox';
    cb.addEventListener('change',function(){{li.classList.toggle('done',cb.checked);}}); lb.appendChild(cb);
    if(tp.icons[i]) lb.appendChild(img(D.up+'assets/icons/act-'+tp.icons[i]+'.svg',40)); lb.appendChild(el('span',null,x)); li.appendChild(lb); ul.appendChild(li); }});
  c.appendChild(ul); if(tp.checked) c.appendChild(el('div','rs-src',D.T.checked+'：'+tp.checked)); box.appendChild(c); }});
}})();
</script>"""
    return page("自社チェックの結果", "Kết quả tự kiểm tra", body, "tools/check/result.html",
                "答えに合わせて、自社が見るべきベトナムの労働法令のテーマと、会社がやることを優先度の順に表示します。",
                "Hiển thị chủ đề luật lao động Việt Nam cần xem và việc cần làm theo mức ưu tiên.")


# ---------- 用語解説（用語集）と自動リンク ----------
# 用語は content/glossary/*.json。代表が確認した（approved: true）用語だけ公開・リンクする。
# リンクは各ページで「その用語が最初に出てくる1か所だけ」。見出し・リンク・ボタン・バッジの中には入れない。
GLOSS = ROOT / "content" / "glossary"
sys.path.insert(0, str(ROOT / "pipeline" / "visuals"))
import glossary_fig  # noqa: E402  用語の図解（SVG）
GLOSSARY = []
GL_CAT_VI = {"賃金": "Tiền lương", "労働時間": "Thời giờ làm việc", "社会保険": "Bảo hiểm xã hội", "税": "Thuế",
             "IT・手続き": "CNTT · Thủ tục", "労働契約": "Hợp đồng lao động", "退職": "Nghỉ việc", "休日・休暇": "Ngày nghỉ",
             "労働組合": "Công đoàn", "外国人雇用": "Lao động nước ngoài", "個人データ": "Dữ liệu cá nhân", "罰則": "Xử phạt",
             "労働安全": "An toàn lao động", "手続き": "Thủ tục", "法令の種類": "Loại văn bản pháp luật", "役所": "Cơ quan nhà nước",
             "このサイトの言葉": "Từ dùng trên trang này"}
GL_SKIP = {"a", "h1", "h2", "h3", "script", "style", "button", "title", "summary", "label", "option", "select", "textarea", "svg", "nav"}
GL_VOID = {"br", "img", "input", "meta", "link", "hr", "source", "path", "circle", "rect", "line", "polyline", "wbr"}
GL_MENTIONS = {}  # (lang, slug) -> {path: title}


def load_glossary():
    out = []
    for f in sorted(GLOSS.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("approved") or INCLUDE_DRAFTS:
            out.append(d)
    return sorted(out, key=lambda d: d.get("no", 999))


def gl_link(doc, path, exclude=""):
    """ページの <main> の中で、各用語の最初の1か所をリンクにする（書き出している言語 LANG で探す）"""
    if not GLOSSARY or "<main>" not in doc:
        return doc
    head, rest = doc.split("<main>", 1)
    main_html, tail = rest.split("</main>", 1)
    up = "../" * path.count("/")
    keys = [(k, d) for d in GLOSSARY if d["id"] != exclude for k in d.get("keys_" + LANG, []) if k]
    if not keys:
        return doc
    keys.sort(key=lambda x: -len(x[0]))
    if LANG == "vi":
        pat = re.compile("|".join(r"(?<![\wÀ-ỹ])" + re.escape(k) + r"(?![\wÀ-ỹ])" for k, _ in keys), re.I)
    else:
        pat = re.compile("|".join(re.escape(k) for k, _ in keys))
    norm = (lambda k: k.lower()) if LANG == "vi" else (lambda k: k)
    bykey = {norm(k): d for k, d in keys}
    m = re.search(r"<title>(.*?) \| HR Hands</title>", head)
    title = html.unescape(m.group(1)) if m else path
    done, stack, out = set(), [], []

    def rep(mm):
        k = mm.group(0)
        d = bykey.get(norm(k))
        if not d or d["id"] in done:
            return k
        done.add(d["id"])
        GL_MENTIONS.setdefault((LANG, d["id"]), {})[path] = title
        return f'<a class="gl" href="{up}glossary/{d["id"]}.html" data-tip="{E(d["short_" + LANG])}">{k}</a>'

    for tok in re.split(r"(<[^>]+>)", main_html):
        if tok.startswith("<"):
            mt = re.match(r"<(/?)([a-zA-Z0-9]+)([^>]*)>", tok)
            if mt and not tok.endswith("/>") and mt.group(2).lower() not in GL_VOID:
                name = mt.group(2).lower()
                if mt.group(1):
                    for i in range(len(stack) - 1, -1, -1):
                        if stack[i][0] == name:
                            del stack[i:]
                            break
                else:
                    cls = re.search(r'class="([^"]*)"', mt.group(3) or "")
                    skip = name in GL_SKIP or bool(cls and re.search(r"(^|\s)(badge|b-[a-z]+|cnt|cnt-n|kicker|tile|crumbs|trial-pill)(\s|$)", cls.group(1)))
                    stack.append((name, skip))
            out.append(tok)
        elif not tok.strip() or any(sk for _, sk in stack):
            out.append(tok)
        else:
            out.append(pat.sub(rep, tok))
    return head + "<main>" + "".join(out) + "</main>" + tail


def gl_name(d):
    return d["term_ja"] if LANG == "ja" else d["term_vi"]


def glossary_page(d, topics):
    other = (f'{t("ベトナム語：", "Tiếng Nhật: ")}<b lang="{"vi" if LANG == "ja" else "ja"}">{E(d["term_vi"] if LANG == "ja" else d["term_ja"])}</b>')
    slug = d.get("hub_slug", "")
    hub = topics.get(slug)
    hub_html = ""
    if hub:
        hub_html = (f'<h2>{t("関係するテーマ", "Chủ đề liên quan")}</h2>'
                    f'<a class="tile g-{HUB.get(slug, (0,) * 5)[4]}" href="../topics/{slug}.html">{topic_icon(slug, "../", 56)}'
                    f'<span class="tx">{t(hub["title_ja"], hub["title_vi"], "b")}{t("いまの結論・会社がやること", "Kết luận hiện tại · việc cần làm", "small")}</span><span class="go">›</span></a>')
    ment = GL_MENTIONS.get((LANG, d["id"]), {})
    ups = [(p, ti) for p, ti in ment.items() if p.startswith("updates/U-")]
    rest = [(p, ti) for p, ti in ment.items() if not p.startswith("updates/") and p != "index.html"]
    li = lambda lst: "".join(f'<li><a href="../{p}">{E(ti)}</a></li>' for p, ti in lst[:8])
    ups_html = (f'<h2>{t("この言葉が出てくる最新の法令", "Văn bản mới có dùng từ này")}</h2><ul class="gl-pages">{li(ups)}</ul>' if ups else "")
    rest_html = (f'<h2>{t("この言葉が出てくるページ", "Các trang có dùng từ này")}</h2><ul class="gl-pages">{li(rest)}</ul>' if rest else "")
    rev = d.get("reviewed_at") or ""
    draft = "" if d.get("approved") else f'<p class="gl-draft">{t("下書き（代表の確認前）", "Bản nháp (chưa duyệt)")}</p>'
    body = f"""<div class="page-head"><div class="wrap">
<div class="crumbs"><a href="../index.html">{t("トップ", "Trang chủ")}</a> › <a href="index.html">{t("用語集", "Thuật ngữ")}</a></div>
<div class="kicker">GLOSSARY · {t(d["category_ja"], GL_CAT_VI.get(d["category_ja"], d["category_ja"]))}</div>
<h1>{E(gl_name(d))}</h1>
<p class="sub">{other}</p>
</div></div>
<div class="wrap"><article class="post gl-post">
{draft}
<div class="gl-def"><div class="lb">{t("ひとことで言うと", "Nói ngắn gọn")}</div>{t(d["short_ja"], d["short_vi"], "p")}</div>
{wr_cta("../topics/minimum-wage.html#region-check") if d["id"] in ("wage-regions", "minimum-wage") else ""}
{('<h2>' + t("図で見る", "Xem bằng hình") + '</h2><figure class="gl-figbox">' + glossary_fig.render(d["figure"], LANG) + glossary_fig.render(d["figure"], LANG, narrow=True) + '</figure>') if d.get("figure") else ""}
{hub_html}
{ups_html}
{rest_html}
<p class="back"><a href="index.html">{t("用語集の一覧へ →", "Xem tất cả thuật ngữ →")}</a></p>
<p class="note">{t("初めての人向けに、言葉の意味をやさしく説明したものです。正確な定義や数字は、関係する法令の原文と各ページの出典をご確認ください。法的助言ではありません。最終的な判断と責任は利用する会社にあります。", "Giải thích dễ hiểu cho người mới. Định nghĩa và con số chính xác xin xem văn bản gốc và nguồn ở từng trang. Không phải tư vấn pháp lý. Quyết định và trách nhiệm cuối cùng thuộc về doanh nghiệp sử dụng.")}<br>
{t("作成 ", "Soạn ")}{dfmt(d.get("written_at"))}{(" ／ " + t("担当者の確認 ", "Người phụ trách kiểm tra ") + dfmt(rev)) if rev else ""}</p>
</article></div>"""
    return page(d["term_ja"] + "とは（用語集）", d["term_vi"] + " là gì? (Thuật ngữ)", body, f'glossary/{d["id"]}.html',
                d["short_ja"], d["short_vi"])


def glossary_index_page(terms):
    groups = {}
    for d in terms:
        groups.setdefault(d["category_ja"], []).append(d)
    secs = ""
    for cat, lst in groups.items():
        items = "".join(f'<a class="gl-item" href="{d["id"]}.html">'
                        + (f'<span class="gl-thumb"><img src="../{A()}assets/glossary/{d["id"]}-{LANG}.svg" alt="" loading="lazy" width="680" height="286"></span>' if d.get("figure") else "")
                        + f'<b>{E(gl_name(d))}</b><span class="gl-short">{E(d["short_" + LANG])}</span></a>' for d in lst)
        secs += f'<h2>{t(cat, GL_CAT_VI.get(cat, cat))}<span class="cnt-n">{len(lst)}</span></h2><div class="gl-grid">{items}</div>'
    body = (f'<div class="page-head"><div class="wrap"><div class="kicker">GLOSSARY</div>{t("用語集", "Thuật ngữ", "h1")}'
            f'{t("人事や法令の言葉を、初めての人にもわかるように一言で説明しています。サイトの中で点線のついた言葉にマウスを乗せると説明が出て、クリックするとここに来られます。", "Giải thích ngắn gọn các thuật ngữ nhân sự, pháp luật cho người mới. Di chuột vào từ có gạch chấm để xem giải thích, bấm để đến trang này.", "p", CLS_SUB)}'
            f'</div></div><section class="pad"><div class="wrap">{secs}'
            f'<p class="note">{t("言葉の意味をやさしく説明したもので、法的助言ではありません。最終的な判断と責任は利用する会社にあります。", "Giải thích dễ hiểu, không phải tư vấn pháp lý. Quyết định và trách nhiệm cuối cùng thuộc về doanh nghiệp sử dụng.")}<br>{t("最終更新 " + UPDATED, "Cập nhật " + UPDATED)}</p>'
            f'</div></section>')
    return page("用語集", "Thuật ngữ", body, "glossary/index.html",
                "ベトナムの人事・法令の言葉を、初めての人向けに日越で一言説明する用語集。",
                "Thuật ngữ nhân sự, pháp luật Việt Nam giải thích ngắn gọn bằng tiếng Việt và tiếng Nhật.")


# ---------- 改正の影響チェック＋報告書（2026-12-29） ----------
# 利用者は日系企業だけでなく現地（地場）企業も。報告書は「経営者・社内向け」が基本で、「日本の本社向け」はオプション。
# 自社の条件（自社チェックと同じ10問）から、新法令速報ごとに「対応する／確認／対象外／参考」を出し、
# 対応状況・選んだ対応案・メモを記録して、報告書（日本語・ベトナム語）を作る。
# 答えと記録はこのブラウザの中（localStorage）だけに置き、サーバーには送らない。ファイルに保存して持ち帰れる。
IMPACT = json.loads((ROOT / "content" / "tools" / "impact.json").read_text(encoding="utf-8"))


def impact_page(updates):
    L = lambda ja, vi: ja if LANG == "ja" else vi
    ups = []
    for d in sorted(updates, key=lambda x: x["effective"], reverse=True):
        r = IMPACT["rules"].get(d["id"])
        if not r or d.get("approved") is not True:
            continue
        opt = IMPACT["options"].get(r.get("opt", ""), None)
        ups.append({"id": d["id"], "eff": d["effective"], "imp": d["impact"], "hub": d["hub_slug"], "no": d["law_no"],
                    "tja": d["title_ja"], "tvi": d["title_vi"], "todo": [L(a, (d.get("todo_vi") or [a])[i] if i < len(d.get("todo_vi") or []) else a) for i, a in enumerate(d["todo_ja"])],
                    "rules": [[x[1], x[2], x[3]] for x in r["r"]], "opt": opt, "checked": d.get("data_checked", "")})
    conds = ",".join("[" + ",".join(f"function(a){{return {x[0]};}}" for x in IMPACT["rules"][u["id"]]["r"]) + "]" for u in ups)
    labels = {k: {"q": [qja, qvi], "o": {v: [a, b] for v, a, b in opts}} for k, qja, qvi, _, opts in CHECK_Q}
    dl = [["2027-01-01", "新しい最低賃金の開始", "Áp dụng lương tối thiểu mới"],
          ["2027-01-10", "労働衛生・労災の報告（この日より前に）", "Báo cáo y tế lao động, tai nạn (trước ngày này)"],
          ["2027-03-01", "祝日・テトが年13日に／労働安全衛生法の改正", "Nghỉ lễ 13 ngày/năm · Luật ATVSLĐ sửa đổi"],
          ["2027-03-31", "個人所得税の年末調整（会社が代行）", "Quyết toán thuế TNCN (DN làm thay)"],
          ["2027-06-05", "労働者の使用状況の報告（この日より前に）", "Báo cáo tình hình sử dụng lao động (trước ngày này)"]]
    data = json.dumps({"ups": ups, "labels": labels, "dl": dl, "sample": CHECK_SAMPLE, "lang": LANG, "up": "../../" + A()}, ensure_ascii=False)
    qsel = "".join(f'<label class="im-q"><span>{t(qja, qvi)}</span><select name="{k}"><option value="">{t("選んでください", "Chọn")}</option>'
                   + "".join(f'<option value="{v}">{L(a, b)}</option>' for v, a, b in opts) + "</select>" + (reg_help("../../") if k == "region" else "") + "</label>"
                   for k, qja, qvi, _, opts in CHECK_Q)
    body = f"""<div class="page-head"><div class="wrap"><div class="ph-row"><div><div class="kicker">IMPACT CHECK</div>
{t("改正の影響チェック：うちの会社は何をする？", "Kiểm tra ảnh hưởng: công ty tôi cần làm gì?", "h1")}
{t("自社の条件を入れると、新しい法令ごとに「対応する／確認する／対象外」がわかります。対応状況を記録すると、経営者・社内向けの報告書がそのまま作れます（日本の本社向けにも切り替えられます）。", "Nhập điều kiện của DN để biết với từng văn bản mới: cần xử lý / cần kiểm tra / không áp dụng. Ghi tình trạng xử lý để tạo ngay báo cáo cho ban lãnh đạo, nội bộ (có thể chuyển sang báo cáo gửi trụ sở chính tại Nhật).", "p", ' class="sub"')}
</div><img class="ph-ill" src="../../{A()}assets/illust/hub-todo.svg" alt=""></div></div></div>
<section class="pad"><div class="wrap">
<div class="safe">{t("会社名や個人の名前は送りません。答えと記録はこのブラウザの中だけに保存されます。別のパソコンで続けるときは「記録をファイルに保存」を使ってください。", "Không gửi tên công ty hay tên cá nhân. Câu trả lời và ghi chép chỉ lưu trong trình duyệt này. Muốn tiếp tục trên máy khác, hãy dùng “Lưu ghi chép ra tệp”.")}</div>

<h2 class="im-h"><span class="im-n">1</span>{t("自社の条件", "Điều kiện của doanh nghiệp")}</h2>
<details class="im-cond" id="imCond"><summary><span id="imCondSum"></span><span class="im-edit">{t("条件を直す", "Sửa điều kiện")}</span></summary>
<div class="im-qs" id="imQs">{qsel}</div>
<p class="tnote">{t("自社チェック（10問）と同じ質問です。自社チェックに答えていれば、その答えが入ります。", "Cùng câu hỏi với Tự kiểm tra (10 câu). Nếu đã trả lời Tự kiểm tra, câu trả lời sẽ được điền sẵn.")}</p>
</details>
<p class="tnote"><a href="#" id="imSample">{t("サンプルの会社（第1地域・50〜199人・外国人あり・現場作業あり）で試す", "Thử với DN mẫu (vùng I, 50–199 người, có người nước ngoài, có hiện trường)")}</a></p>

<h2 class="im-h"><span class="im-n">2</span>{t("新しい法令ごとの影響と対応", "Ảnh hưởng và cách xử lý theo từng văn bản mới")}</h2>
<div class="im-bar">
<label>{t("表示する期間", "Khoảng thời gian")} <select id="imRange">
<option value="12">{t("これから施行＋直近12か月", "Sắp có hiệu lực + 12 tháng gần đây")}</option>
<option value="3">{t("これから施行＋直近3か月", "Sắp có hiệu lực + 3 tháng gần đây")}</option>
<option value="0">{t("これから施行されるものだけ", "Chỉ văn bản sắp có hiệu lực")}</option>
<option value="all">{t("すべて（2025年7月以降）", "Tất cả (từ 07/2025)")}</option></select></label>
<label class="im-chk"><input type="checkbox" id="imHideNa" checked> {t("対象外・参考を隠す", "Ẩn mục không áp dụng / tham khảo")}</label>
<div class="im-cnt" id="imCnt"></div></div>
<div class="im-prog-box" id="imProg"></div>
<div id="imList"></div>

<h2 class="im-h"><span class="im-n">3</span>{t("報告書（経営者・社内向け）", "Báo cáo (cho ban lãnh đạo, nội bộ)")}</h2>
<div class="im-rep">
<div class="im-rep-ctl">
<label>{t("会社名（任意・報告文にだけ入ります）", "Tên công ty (tùy chọn, chỉ đưa vào báo cáo)")}<input type="text" id="imCo" maxlength="80"></label>
<label>{t("報告の相手", "Gửi cho")}<select id="imAud"><option value="in">{t("経営者・社内", "Ban lãnh đạo, nội bộ")}</option><option value="hq">{t("日本の本社（オプション）", "Trụ sở chính tại Nhật (tùy chọn)")}</option></select></label>
<label>{t("報告の言語", "Ngôn ngữ báo cáo")}<select id="imRL"><option value="ja">日本語</option><option value="vi">Tiếng Việt</option></select></label>
</div>
<textarea id="imRep" readonly rows="18"></textarea>
<div class="im-rep-btn">
<button class="btn btn-main" type="button" id="imCopy">{t("報告文をコピー", "Sao chép báo cáo")}</button>
<button class="btn btn-ghost" type="button" id="imPrint">{t("印刷・PDFにする", "In / lưu PDF")}</button>
<button class="btn btn-ghost" type="button" id="imSave">{t("記録をファイルに保存", "Lưu ghi chép ra tệp")}</button>
<label class="btn btn-ghost im-load">{t("ファイルから読み込む", "Mở từ tệp")}<input type="file" id="imLoad" accept=".json,application/json" hidden></label>
<span class="im-msg" id="imMsg" role="status"></span>
</div>
<pre class="im-print" id="imPrintBox"></pre>
</div>

<p class="note">{t("判定は、答えと公開されている法令をもとにした一般的な目安で、法的助言ではありません。当てはまるかどうかの最終的な判断と責任は利用する会社にあります。重要な判断の前には専門家にご確認ください。", "Kết quả là ước tính chung dựa trên câu trả lời và văn bản pháp luật đã công bố, không phải tư vấn pháp lý. Quyết định cuối cùng và trách nhiệm thuộc về doanh nghiệp sử dụng. Vui lòng hỏi chuyên gia trước khi quyết định quan trọng.")}<br>
{t("根拠：各法令の速報ページ（出典・データの確認日つき）。対応案は、法令データベースの「義務・期限一覧」（確定）から。", "Căn cứ: trang tin của từng văn bản (có nguồn và ngày kiểm tra). Phương án xử lý lấy từ “danh sách nghĩa vụ · thời hạn” (đã xác nhận) trong cơ sở dữ liệu pháp luật.")}<br>{t("最終更新 " + UPDATED, "Cập nhật " + UPDATED)}</p>
</div></section>
<script>
(function(){{
var D={data}, C=[{conds}], KEY='spacea_impact';
var S={{a:{{}},st:{{}},co:'',range:'12',hide:true,rl:D.lang,aud:'in'}};
function load(){{try{{var x=JSON.parse(localStorage.getItem(KEY)||'null'); if(x) S=Object.assign(S,x);}}catch(e){{}}
  if(!Object.keys(S.a).length){{try{{var c=JSON.parse(sessionStorage.getItem('spacea_check')||'null'); if(c) S.a=c;}}catch(e){{}}}}}}
function save(){{try{{localStorage.setItem(KEY,JSON.stringify(S));}}catch(e){{}}}}
function el(tag,cls,txt){{var e=document.createElement(tag); if(cls)e.className=cls; if(txt!=null)e.textContent=txt; return e;}}
var J=D.lang==='ja';
var TX={{
 st:{{do:J?'対応する':'Cần xử lý',check:J?'当てはまるか確認':'Cần kiểm tra',na:J?'対象外':'Không áp dụng',info:J?'参考':'Tham khảo'}},
 prog:[['todo',J?'未対応':'Chưa xử lý'],['doing',J?'対応中':'Đang xử lý'],['done',J?'対応済み':'Đã xử lý'],['skip',J?'当てはまらなかった':'Không áp dụng']],
 eff:J?'施行':'Hiệu lực', todo:J?'会社がやること':'Việc DN cần làm', opt:J?'対応案（選ぶ）':'Phương án xử lý (chọn)',
 lv:J?['最低限','標準','推奨']:['Tối thiểu','Tiêu chuẩn','Khuyến nghị'], memo:J?'メモ（対応内容・担当・日付など）':'Ghi chú (nội dung, người phụ trách, ngày…)',
 more:J?'速報を読む':'Đọc tin', det:J?'やること・対応案・メモ':'Việc cần làm · phương án · ghi chú', memoK:J?'メモ':'Ghi chú', need:J?'先に自社の条件を選んでください（未回答の質問があっても、分かる範囲で判定します）。':'Hãy chọn điều kiện của DN trước (vẫn đánh giá trong phạm vi đã trả lời).',
 cnt:function(n,d,c){{return J?('表示 '+n+'件（対応する '+d+'・確認 '+c+'）'):('Hiển thị '+n+' mục (cần xử lý '+d+' · cần kiểm tra '+c+')');}},
 future:J?'これから':'Sắp tới', copied:J?'コピーしました':'Đã sao chép', saved:J?'ファイルに保存しました':'Đã lưu tệp', loaded:J?'読み込みました':'Đã mở tệp', bad:J?'読み込めないファイルです':'Không đọc được tệp',
 none:J?'未回答':'Chưa trả lời', ans:J?'件に回答':' câu đã trả lời'
}};
function fmt(s,lang){{var p=s.split('-'); return lang==='ja'?(p[0]+'/'+(+p[1])+'/'+(+p[2])):((p[2])+'/'+p[1]+'/'+p[0]);}}
function judge(u,i){{var a=S.a; for(var k=0;k<u.rules.length;k++){{var ok=false; try{{ok=C[i][k](a);}}catch(e){{}} if(ok) return u.rules[k];}} return u.rules[u.rules.length-1];}}
function inRange(u){{var today=new Date(); today.setHours(0,0,0,0); var e=new Date(u.eff+'T00:00:00');
  if(e>=today) return true; if(S.range==='all') return true; if(S.range==='0') return false;
  var m=+S.range; var lim=new Date(today); lim.setMonth(lim.getMonth()-m); return e>=lim;}}
// 条件
var qs=document.getElementById('imQs');
function condSum(){{var n=0; Object.keys(D.labels).forEach(function(k){{if(S.a[k]) n++;}});
  var box=document.getElementById('imCondSum'); box.textContent='';
  if(!n){{box.textContent=TX.none; return;}}
  Object.keys(D.labels).forEach(function(k){{ if(!S.a[k]) return; var L=D.labels[k];
    box.appendChild(el('span','tag',(J?L.q[0]:L.q[1])+'：'+(J?L.o[S.a[k]][0]:L.o[S.a[k]][1]))); }});}}
Array.prototype.forEach.call(qs.querySelectorAll('select'),function(s){{ s.addEventListener('change',function(){{ if(s.value) S.a[s.name]=s.value; else delete S.a[s.name];
  try{{sessionStorage.setItem('spacea_check',JSON.stringify(S.a));}}catch(e){{}} save(); render(); }}); }});
document.getElementById('imSample').addEventListener('click',function(e){{e.preventDefault(); S.a=Object.assign({{}},D.sample); save(); render();}});
// 一覧
var list=document.getElementById('imList'), OPEN={{}}, prog={{}};
function render(){{
  Array.prototype.forEach.call(qs.querySelectorAll('select'),function(s){{s.value=S.a[s.name]||'';}}); condSum();
  document.getElementById('imRange').value=S.range; document.getElementById('imHideNa').checked=S.hide;
  document.getElementById('imCo').value=S.co||''; document.getElementById('imRL').value=S.rl||D.lang; document.getElementById('imAud').value=S.aud||'in';
  list.textContent=''; prog={{}}; var n=0,nd=0,nc=0, today=new Date(); today.setHours(0,0,0,0);
  if(!Object.keys(S.a).length) list.appendChild(el('p','im-need',TX.need));
  D.ups.forEach(function(u,i){{ if(!inRange(u)) return; var j=judge(u,i); var s=j[0];
    if(S.hide&&(s==='na'||s==='info')) return; n++; if(s==='do')nd++; if(s==='check')nc++;
    var st=S.st[u.id]||{{}}; var c=el('article','im-card s-'+s);
    var hd=el('div','im-hd'); hd.appendChild(el('span','im-st st-'+s,TX.st[s]));
    var fut=new Date(u.eff+'T00:00:00')>=today; hd.appendChild(el('span','im-eff'+(fut?' fut':''),TX.eff+' '+fmt(u.eff,D.lang)+(fut?'（'+TX.future+'）':'')));
    hd.appendChild(el('span','im-imp',(J?'影響度：':'Mức ảnh hưởng: ')+(u.imp==='対応必須'?(J?'対応必須':'Bắt buộc'):u.imp==='要確認'?(J?'要確認':'Cần kiểm tra'):(J?'参考':'Tham khảo'))));
    c.appendChild(hd); var h=el('h3',null,J?u.tja:u.tvi); c.appendChild(h);
    c.appendChild(el('p','im-why',J?j[1]:j[2]));
    if(s==='do'||s==='check'){{
      var row=el('div','im-row'); var sel=document.createElement('select'); sel.className='im-prog';
      TX.prog.forEach(function(p){{var o=document.createElement('option'); o.value=p[0]; o.textContent=p[1]; sel.appendChild(o);}}); sel.value=st.s||'todo';
      sel.addEventListener('change',function(){{set(u.id,'s',sel.value); render();}}); row.appendChild(sel);
      if(u.opt&&st.o!=null) row.appendChild(el('span','im-chosen',TX.lv[st.o]+'：'+(J?u.opt.ja:u.opt.vi)[st.o]));
      c.appendChild(row);
      var dt=document.createElement('details'); dt.className='im-det'; if(OPEN[u.id]) dt.open=true;
      dt.addEventListener('toggle',function(){{OPEN[u.id]=dt.open;}});
      dt.appendChild(el('summary',null,TX.det));
      var ul=el('ul','im-todo'); u.todo.forEach(function(x){{ul.appendChild(el('li',null,x));}}); dt.appendChild(el('div','im-k',TX.todo)); dt.appendChild(ul);
      if(u.opt){{ dt.appendChild(el('div','im-k',TX.opt)); var og=el('div','im-opts');
        (J?u.opt.ja:u.opt.vi).forEach(function(x,k){{ var lb=el('label','im-opt'+(st.o===k?' on':'')); var r=document.createElement('input'); r.type='radio'; r.name='o_'+u.id; r.checked=st.o===k;
          r.addEventListener('change',function(){{set(u.id,'o',k); render();}}); lb.appendChild(r); lb.appendChild(el('b',null,TX.lv[k])); lb.appendChild(el('span',null,x)); og.appendChild(lb); }});
        dt.appendChild(og); }}
      var m=document.createElement('input'); m.type='text'; m.className='im-memo'; m.placeholder=TX.memo; m.value=st.m||''; m.maxLength=200;
      m.addEventListener('input',function(){{set(u.id,'m',m.value); report();}}); dt.appendChild(el('div','im-k',TX.memoK)); dt.appendChild(m);
      var more=el('a','im-more',TX.more+' →'); more.href='../../updates/'+u.id+'.html'; dt.appendChild(more);
      c.appendChild(dt);
      if(st.s==='done') c.classList.add('done'); var ps=st.s||'todo'; prog[ps]=(prog[ps]||0)+1;
    }} else {{ var more=el('a','im-more',TX.more+' →'); more.href='../../updates/'+u.id+'.html'; c.appendChild(more); }}
    list.appendChild(c); }});
  document.getElementById('imCnt').textContent=TX.cnt(n,nd,nc);
  var pb=document.getElementById('imProg'); pb.textContent=''; var tot=(prog.todo||0)+(prog.doing||0)+(prog.done||0);
  if(tot){{ var bar=el('div','im-pbar'); [['done','#5BA88F'],['doing','#E8A65D'],['todo','#E3EAEA']].forEach(function(x){{ if(prog[x[0]]){{var i=el('i'); i.style.width=(prog[x[0]]/tot*100)+'%'; i.style.background=x[1]; bar.appendChild(i);}} }});
    pb.appendChild(bar); var lg=el('div','im-plg'); TX.prog.slice(0,3).forEach(function(p){{lg.appendChild(el('span','pl-'+p[0],p[1]+' '+(prog[p[0]]||0)));}}); pb.appendChild(lg); }}
  if(!Object.keys(S.a).length) document.getElementById('imCond').open=true;
  report(); }}
function set(id,k,v){{S.st[id]=S.st[id]||{{}}; S.st[id][k]=v; save();}}
// 報告文
function report(){{
  var R=S.rl||'ja', JA=R==='ja', today=new Date(); today.setHours(0,0,0,0);
  var ym=JA?(today.getFullYear()+'年'+(today.getMonth()+1)+'月'):('Tháng '+(today.getMonth()+1)+'/'+today.getFullYear());
  var P={{todo:JA?'未対応':'Chưa xử lý',doing:JA?'対応中':'Đang xử lý',done:JA?'対応済み':'Đã xử lý',skip:JA?'当てはまらなかった':'Không áp dụng'}};
  var L=[]; var co=(S.co||'').trim();
  var HQ=S.aud==='hq';
  L.push(HQ?(JA?('【ベトナム法人 人事・労務の法令対応報告（本社向け）】'+ym):('【Báo cáo tuân thủ pháp luật lao động – nhân sự (gửi trụ sở chính)】'+ym)):(JA?('【人事・労務の法令対応報告】'+ym):('【Báo cáo tuân thủ pháp luật lao động – nhân sự】'+ym)));
  if(co) L.push((JA?'会社：':'Công ty: ')+co);
  var tds=today.getFullYear()+'-'+('0'+(today.getMonth()+1)).slice(-2)+'-'+('0'+today.getDate()).slice(-2); L.push((JA?'作成日：':'Ngày lập: ')+fmt(tds,R));
  L.push('');
  var cond=[]; Object.keys(D.labels).forEach(function(k){{ if(S.a[k]){{var Q=D.labels[k]; cond.push((JA?Q.q[0]:Q.q[1])+'：'+(JA?Q.o[S.a[k]][0]:Q.o[S.a[k]][1]));}} }});
  L.push(JA?'■ 会社の条件':'■ Điều kiện doanh nghiệp'); L.push(cond.length?('・'+cond.join('\\n・')):(JA?'・未回答':'・Chưa trả lời')); L.push('');
  var items=[], open=[]; D.ups.forEach(function(u,i){{ if(!inRange(u)) return; var j=judge(u,i); if(j[0]!=='do'&&j[0]!=='check') return;
    var st=S.st[u.id]||{{}}; var s=st.s||'todo'; if(s==='skip') return;
    var line='・'+(JA?u.tja:u.tvi)+'\\n　'+(JA?'施行 ':'Hiệu lực ')+fmt(u.eff,R)+' ／ '+(JA?'判定：':'Đánh giá: ')+(j[0]==='do'?(JA?'対応する':'Cần xử lý'):(JA?'当てはまるか確認':'Cần kiểm tra'))+' ／ '+(JA?'状況：':'Tình trạng: ')+P[s];
    if(u.opt&&st.o!=null) line+='\\n　'+(JA?'対応：':'Phương án: ')+['最低限','標準','推奨'].map(function(x,k){{return JA?x:['Tối thiểu','Tiêu chuẩn','Khuyến nghị'][k];}})[st.o]+'｜'+(JA?u.opt.ja:u.opt.vi)[st.o];
    if(st.m) line+='\\n　'+(JA?'メモ：':'Ghi chú: ')+st.m;
    items.push(line); if(s!=='done') open.push('・'+(JA?u.tja:u.tvi)+'（'+P[s]+'）'); }});
  L.push((JA?'■ 対象期間の法令と対応状況（':'■ Văn bản trong kỳ và tình trạng xử lý (')+items.length+(JA?'件）':' mục)'));
  L.push(items.length?items.join('\\n'):(JA?'・該当なし':'・Không có')); L.push('');
  L.push(JA?'■ 未完了の件（要注意）':'■ Mục chưa hoàn thành (cần lưu ý)'); L.push(open.length?open.join('\\n'):(JA?'・なし':'・Không có')); L.push('');
  var lim=new Date(today); lim.setDate(lim.getDate()+90); var nx=[];
  D.dl.forEach(function(d){{var dt=new Date(d[0]+'T00:00:00'); if(dt>=today&&dt<=lim) nx.push('・'+fmt(d[0],R)+'　'+(JA?d[1]:d[2]));}});
  L.push(JA?'■ これからの期限（90日以内）':'■ Các mốc sắp tới (trong 90 ngày)'); L.push(nx.length?nx.join('\\n'):(JA?'・なし':'・Không có')); L.push('');
  L.push(JA?'※ 公開されている法令をもとにした一般的な情報で、法的助言ではありません。最終的な判断と責任は当社にあります。根拠：HR Hands（SPACE A）の各法令ページ。':'※ Thông tin chung dựa trên văn bản pháp luật đã công bố, không phải tư vấn pháp lý. Quyết định và trách nhiệm cuối cùng thuộc về công ty. Căn cứ: các trang văn bản trên HR Hands (SPACE A).');
  var txt=L.join('\\n'); document.getElementById('imRep').value=txt; document.getElementById('imPrintBox').textContent=txt; return txt; }}
// 操作
document.getElementById('imRange').addEventListener('change',function(e){{S.range=e.target.value; save(); render();}});
document.getElementById('imHideNa').addEventListener('change',function(e){{S.hide=e.target.checked; save(); render();}});
document.getElementById('imCo').addEventListener('input',function(e){{S.co=e.target.value; save(); report();}});
document.getElementById('imRL').addEventListener('change',function(e){{S.rl=e.target.value; save(); report();}});
document.getElementById('imAud').addEventListener('change',function(e){{S.aud=e.target.value; if(S.aud==='hq'){{S.rl='ja'; document.getElementById('imRL').value='ja';}} save(); report();}});
function msg(t){{var m=document.getElementById('imMsg'); m.textContent=t; setTimeout(function(){{m.textContent='';}},2500);}}
document.getElementById('imCopy').addEventListener('click',function(){{var t=report(); var ta=document.getElementById('imRep');
  if(navigator.clipboard&&navigator.clipboard.writeText){{navigator.clipboard.writeText(t).then(function(){{msg(TX.copied);}},function(){{ta.select(); document.execCommand('copy'); msg(TX.copied);}});}}
  else{{ta.select(); document.execCommand('copy'); msg(TX.copied);}} }});
document.getElementById('imPrint').addEventListener('click',function(){{report(); document.body.classList.add('im-printing'); window.print(); setTimeout(function(){{document.body.classList.remove('im-printing');}},500);}});
document.getElementById('imSave').addEventListener('click',function(){{var b=new Blob([JSON.stringify({{tool:'spacea-impact',v:1,saved:new Date().toISOString(),data:S}},null,1)],{{type:'application/json'}});
  var a=document.createElement('a'); a.href=URL.createObjectURL(b); a.download='hr-impact-'+new Date().toISOString().slice(0,10)+'.json'; document.body.appendChild(a); a.click(); a.remove(); msg(TX.saved);}});
document.getElementById('imLoad').addEventListener('change',function(e){{var f=e.target.files[0]; if(!f) return; var r=new FileReader();
  r.onload=function(){{try{{var x=JSON.parse(r.result); if(x.tool!=='spacea-impact'||!x.data) throw 0; S=Object.assign(S,x.data); save(); render(); msg(TX.loaded);}}catch(err){{msg(TX.bad);}} e.target.value='';}}; r.readAsText(f);}});
load(); render();
}})();
</script>"""
    return page("改正の影響チェック（報告書つき）", "Kiểm tra ảnh hưởng của thay đổi pháp luật (kèm báo cáo)", body, "tools/impact/index.html",
                "自社の条件を入れると、ベトナムの新しい労働法令ごとに対応が必要かがわかり、対応状況から経営者・社内向けの報告書を作れます。",
                "Nhập điều kiện DN để biết từng văn bản lao động mới có cần xử lý không, và tạo báo cáo cho ban lãnh đạo, nội bộ từ tình trạng xử lý.")


# ---------- はじめての方へ（2026-12-30 試作・まだメニューにはつながない） ----------
# もと：SPACE AスタッフのHR担当者の業務と悩みの調査（HR - Search、2026年12月）。
# 悩み → このサイトの解決策（サービス）の対応を1ページにまとめる。数字・事例・体験談は書かない。
ST_OK, ST_SOON, ST_PART, ST_OUT = ("使える", "Dùng ngay", "ok"), ("準備中", "Đang chuẩn bị", "warn"), ("一部", "Một phần", "deep"), ("対象外", "Chưa hỗ trợ", "mute")


def start_page():
    up = "../"
    def lk(href, ja, vi, st=ST_OK):
        b = badge(st[0], st[1], st[2])
        if st in (ST_SOON, ST_OUT) and not href:
            return f'<span class="st-sol off">{t(ja, vi, "b")}{b}</span>'
        return f'<a class="st-sol" href="{up}{href}">{t(ja, vi, "b")}{b}{ic("arrow", 16, "#336666", 2.2)}</a>'
    probs = [
        ("01", "doc", "情報がばらばら", "Thông tin phân tán",
         "法令の情報が、政府のサイトやいろいろな場所に散らばっていて、信頼できるまとめがない。",
         "Thông tin pháp luật nằm rải rác ở cổng Chính phủ và nhiều nơi khác, không có nơi tổng hợp đáng tin cậy.",
         "労働・社会保険・税の法令を15のテーマにまとめ、すべてに政府の出典と確認日を付けています。",
         "Tổng hợp luật lao động, BHXH, thuế thành 15 chủ đề; mọi nội dung đều ghi nguồn chính thức và ngày kiểm tra.",
         [("topics/index.html", "法令を調べる（15テーマ）", "Tra cứu pháp luật (15 chủ đề)", ST_OK),
          ("glossary/index.html", "用語集", "Thuật ngữ", ST_OK)]),
        ("02", "spark", "法令が複雑で、よく変わる", "Pháp luật phức tạp, thay đổi thường xuyên",
         "改正が多く、場合によって当てはめ方も違うので、追いつけない。",
         "Văn bản sửa đổi nhiều, cách áp dụng khác nhau tùy trường hợp nên khó theo kịp.",
         "新しい法令を、施行日の近い順に要点と「会社がやること」で紹介します。自社に当てはまるかも判定できます。",
         "Giới thiệu văn bản mới theo thứ tự ngày hiệu lực, kèm ý chính và “việc công ty cần làm”. Có thể kiểm tra DN có thuộc diện áp dụng không.",
         [("updates/index.html", "最新の法令", "Pháp luật mới", ST_OK),
          ("tools/impact/index.html", "改正の影響チェック", "Kiểm tra ảnh hưởng của thay đổi", ST_OK),
          ("", "自社に関係する法令のお知らせ（無料登録）", "Thông báo văn bản liên quan (đăng ký miễn phí)", ST_SOON)]),
        ("03", "scale", "知っていても、実務に当てはめられない", "Biết quy định nhưng không biết áp dụng",
         "規定は知っていても、自社の業務で何をすればよいかがわからない。",
         "Biết quy định nhưng không biết công ty mình cần làm gì trong công việc thực tế.",
         "給与・社会保険・入社・退職などの実務を、手順とチェックリストで解説します。10の質問で、自社が見るべきテーマもわかります。",
         "Hướng dẫn thực hành về lương, BHXH, tuyển dụng, nghỉ việc bằng các bước và danh sách kiểm tra. Trả lời 10 câu hỏi để biết DN cần xem chủ đề nào.",
         [("articles/index.html", "実務の解説", "Hướng dẫn thực hành", ST_OK),
          ("tools/check/index.html", "自社チェック（10問）", "Tự kiểm tra DN (10 câu)", ST_OK)]),
        ("04", "calc", "同じ手作業のくり返し", "Việc hành chính lặp lại",
         "給与や保険料の確認、書類づくりを、毎回手作業でしている。",
         "Kiểm tra lương, phí bảo hiểm, soạn hồ sơ đều phải làm thủ công mỗi lần.",
         "最低賃金・手取り・残業代・退職手当をその場で計算できます。よく使う書類は、日越で作れます。",
         "Tính ngay lương tối thiểu, thực nhận, làm thêm giờ, trợ cấp thôi việc. Soạn nhanh văn bản thường dùng bằng song ngữ.",
         [("tools/calc/index.html", "手取り・残業代・退職手当", "Thực nhận · làm thêm · trợ cấp thôi việc", ST_OK),
          ("tools/payroll/index.html", "給与チェック（最低賃金・保険の上限・残業）", "Kiểm tra lương (tối thiểu, trần bảo hiểm, làm thêm)", ST_OK)]),
        ("05", "check", "手順・書式がそろっていない", "Thiếu quy trình và biểu mẫu thống nhất",
         "決まった手順や書式、やり方の説明がなく、人によってやり方が違う。",
         "Không có quy trình, biểu mẫu, hướng dẫn thống nhất nên mỗi người làm một kiểu.",
         "行政への報告の期限・提出先・写す数字をまとめ、書式はベトナムの様式に合わせています。",
         "Tổng hợp hạn, nơi nộp và số liệu cần nhập của báo cáo hành chính; biểu mẫu theo thể thức Việt Nam.",
         [("tools/calendar/index.html", "HRカレンダー（期限と提出先）", "Lịch HR (hạn và nơi nộp)", ST_OK),
          ("tools/docs/index.html", "書類のかんたん作成", "Lập văn bản nhanh", ST_OK),
          ("tools/onboard/index.html", "入社・退職のチェックリスト", "Danh sách kiểm tra vào/nghỉ việc", ST_OK),
          ("tools/rules/index.html", "就業規則・労働契約の改正点チェック", "Rà soát nội quy, hợp đồng", ST_OK)]),
        ("06", "users", "相談できる専門家がいない", "Thiếu hỗ trợ chuyên môn",
         "難しい場面に当たったとき、相談できる人や、他社の経験を聞ける場所がない。",
         "Khi gặp tình huống khó, không có người để hỏi hay nơi để nghe kinh nghiệm của DN khác.",
         "HR担当者どうしが聞き合える場所と、専門家に短時間で相談できるサービスを準備しています。",
         "Đang chuẩn bị nơi người làm HR hỏi đáp lẫn nhau và dịch vụ tư vấn ngắn với chuyên gia.",
         [("index.html#learn", "HRコミュニティ・ライブ勉強会（2027年〜）", "Cộng đồng HR · Hội thảo trực tuyến (từ 2027)", ST_SOON),
          ("index.html#learn", "専門家に短時間で相談（2028年〜）", "Tư vấn ngắn với chuyên gia (từ 2028)", ST_SOON)]),
    ]
    ph = "".join(
        f'<article class="st-row"><div class="st-pb"><div class="st-no">{no}</div><div>{t(a, b, "h3")}{t(c, d, "p")}</div></div>'
        f'<div class="st-ar">{ic("arrow", 26, "#279F9F", 2.4)}</div>'
        f'<div class="st-sv"><div class="st-svh"><span class="ib">{ic(i, 22, "#FFFFFF")}</span>{t("このサイトでは", "Trên trang này", "span")}</div>{t(e, f, "p")}<div class="st-sols">{"".join(lk(*x) for x in sols)}</div></div></article>'
        for no, i, a, b, c, d, e, f, sols in probs)
    extra = (f'<div class="st-extra"><span class="ib">{ic("msg", 22, "#B9722E")}</span><div>{t("外国人の上司や本社に説明しにくい", "Khó giải thích quy định Việt Nam cho quản lý người nước ngoài", "b")}'
             f'{t("すべてのページを日本語とベトナム語で読めます。改正の影響チェックの報告書も、日越を切り替えて作れます。", "Mọi trang đều có tiếng Nhật và tiếng Việt. Báo cáo của công cụ kiểm tra ảnh hưởng cũng chuyển được hai ngôn ngữ.", "p")}</div></div>')
    qs = [("今月、会社に影響する法令の変更はある？", "Tháng này có quy định nào thay đổi ảnh hưởng đến công ty không?", "updates/index.html", "最新の法令", "Pháp luật mới", ST_OK),
          ("この規定は、うちの会社に当てはまる？", "Quy định này có áp dụng cho doanh nghiệp của tôi không?", "tools/impact/index.html", "改正の影響チェック", "Kiểm tra ảnh hưởng", ST_OK),
          ("どんな書類を用意して、どんな手順で進める？", "Tôi cần chuẩn bị hồ sơ nào và thực hiện các bước nào?", "articles/index.html", "実務の解説", "Hướng dẫn thực hành", ST_OK),
          ("すぐ使える契約書・決定書・報告書の書式はある？", "Có mẫu hợp đồng, quyết định, báo cáo dùng được ngay không?", "tools/docs/index.html", "書類のかんたん作成", "Lập văn bản nhanh", ST_OK),
          ("この社員の給与・税金・社会保険はどう計算する？", "Trường hợp nhân viên này thì lương, thuế, BHXH tính như thế nào?", "tools/calc/index.html", "手取り・残業代・退職手当の計算", "Tính thực nhận, làm thêm, trợ cấp thôi việc", ST_OK),
          ("今月、どの報告を出す必要がある？", "Tháng này công ty cần nộp những báo cáo nào?", "tools/calendar/index.html", "HRカレンダー", "Lịch HR", ST_OK),
          ("社員との労働契約を終了したいとき、何をする？", "Công ty muốn chấm dứt hợp đồng với nhân viên thì phải làm gì?", "articles/A-007.html", "従業員が辞めるときの実務", "Thực hành khi nhân viên nghỉ việc", ST_OK),
          ("他社のHRは、この問題をどう処理している？", "HR ở doanh nghiệp khác xử lý vấn đề này như thế nào?", "index.html#learn", "HRコミュニティ（2027年〜）", "Cộng đồng HR (từ 2027)", ST_SOON)]
    qh = "".join(f'<a class="st-q" href="{up}{h}"><span class="qm">Q</span>{t(a, b, "b")}<span class="go">{t(c, d)}{badge(st[0], st[1], st[2])}{ic("arrow", 16, "#336666", 2.2)}</span></a>'
                 for a, b, h, c, d, st in qs)
    areas = [("採用", "Tuyển dụng", "労働契約と試用期間のルール（採用活動そのものは扱っていません）", "Quy định về hợp đồng và thử việc (chưa hỗ trợ hoạt động tuyển dụng)", ST_PART, "articles/A-006.html"),
             ("給与・福利厚生", "Lương & phúc lợi", "賃金・残業のルール、給与チェック、手取り・残業代の計算", "Quy định lương, làm thêm; kiểm tra lương; công cụ tính", ST_OK, "topics/wages.html"),
             ("社会保険", "Bảo hiểm xã hội", "保険料・届出・期限のルールと計算", "Quy định và cách tính phí, hồ sơ, thời hạn", ST_OK, "topics/social-insurance.html"),
             ("労使関係", "Quan hệ lao động", "労働契約・就業規則・懲戒・解雇と退職", "Hợp đồng, nội quy, kỷ luật, chấm dứt và nghỉ việc", ST_OK, "topics/labor-contract.html"),
             ("人事総務", "Hành chính nhân sự", "行政への報告と期限、従業員の個人データ", "Báo cáo hành chính và thời hạn; dữ liệu cá nhân người lao động", ST_OK, "topics/reports.html"),
             ("個人所得税", "Thuế TNCN", "控除・扶養・申告のルールと計算", "Quy định giảm trừ, người phụ thuộc, kê khai và cách tính", ST_OK, "topics/pit.html"),
             ("外国人社員の管理", "Quản lý lao động nước ngoài", "労働許可などのルール（期限の管理は準備中）", "Quy định giấy phép lao động (quản lý thời hạn đang chuẩn bị)", ST_OK, "topics/foreign-workers.html"),
             ("研修・能力開発", "Đào tạo & phát triển", "HR担当者向けの動画研修・少人数研修（2027年〜）", "Video đào tạo và đào tạo nhóm nhỏ cho người làm HR (từ 2027)", ST_SOON, "index.html#learn"),
             ("評価", "Đánh giá hiệu suất", "法令の情報が中心のため、今は扱っていません", "Trang tập trung vào thông tin pháp luật nên hiện chưa hỗ trợ", ST_OUT, ""),
             ("エンゲージメント", "Gắn kết nhân viên", "法令の情報が中心のため、今は扱っていません", "Trang tập trung vào thông tin pháp luật nên hiện chưa hỗ trợ", ST_OUT, ""),
             ("人員計画・分析", "Hoạch định & phân tích", "法令の情報が中心のため、今は扱っていません", "Trang tập trung vào thông tin pháp luật nên hiện chưa hỗ trợ", ST_OUT, "")]
    ah = "".join((f'<a class="st-ar2" href="{up}{h}">' if h else '<div class="st-ar2 off">') + f'{t(a, b, "b")}{t(c, d, "span")}{badge(st[0], st[1], st[2])}' + ('</a>' if h else '</div>')
                 for a, b, c, d, st, h in areas)
    steps = [("tools/check/index.html", "check", "自社チェックに答える", "Trả lời tự kiểm tra DN", "10の質問で、自社が見るべきテーマと期限がわかります。", "10 câu hỏi để biết chủ đề và thời hạn DN cần chú ý."),
             ("updates/index.html", "spark", "最新の法令を確かめる", "Xem pháp luật mới", "これから施行される法令と、会社がやることを確認します。", "Xem văn bản sắp có hiệu lực và việc công ty cần làm."),
             ("tools/index.html", "calc", "ツールで手を動かす", "Dùng công cụ", "計算・報告の準備・書類づくりを、その場で進めます。", "Tính toán, chuẩn bị báo cáo, soạn văn bản ngay tại chỗ.")]
    sh = "".join(f'<a class="st-step" href="{up}{h}"><span class="n">{n}</span><span class="ib">{ic(i, 24, "#FFFFFF")}</span>{t(a, b, "b")}{t(c, d, "p")}</a>'
                 for n, (h, i, a, b, c, d) in enumerate(steps, 1))
    body = f"""<div class="page-head"><div class="wrap"><div class="kicker">FOR FIRST-TIME VISITORS</div>
{t("はじめての方へ", "Dành cho người mới", "h1")}
{t("ベトナムで働くHR担当者の悩みを調べて、6つにまとめました。それぞれの悩みに、このサイトで何ができるかを紹介します。", "Chúng tôi đã tìm hiểu những khó khăn của người làm HR tại Việt Nam và gom thành 6 nhóm. Dưới đây là những gì trang này giúp được cho từng khó khăn.", "p", ' class="sub"')}
</div></div>
<section class="st-sec st-video"><div class="wrap">
<div class="st-vid">
<video controls preload="metadata" playsinline poster="{up}{A()}assets/video/intro_{LANG}.jpg"><source src="{up}{A()}assets/video/intro_{LANG}.mp4" type="video/mp4"></video>
<div class="st-vid-x"><div class="kicker">30-SECOND INTRO</div>{t("30秒でわかる HR Hands", "Hiểu HR Hands trong 30 giây", "h2")}{t("このサイトでできることを、30秒の動画にまとめました。法令の図解（15テーマ）、無料のツール・書式8つ、個人情報を集めない作りを紹介しています。", "Video 30 giây giới thiệu những gì trang này giúp được: luật bằng hình (15 chủ đề), 8 công cụ và biểu mẫu miễn phí, và cách chúng tôi không thu thập dữ liệu cá nhân.", "p")}{t("音楽のみ・ナレーションなし", "Chỉ có nhạc nền, không lời thoại", "small")}</div>
</div>
</div></section>
<section class="st-sec"><div class="wrap">
<div class="sec-head"><div><div class="kicker">PROBLEMS &amp; SOLUTIONS</div>{t("HR担当者の6つの悩みと、このサイトの解決策", "6 khó khăn của người làm HR và giải pháp trên trang này", "h2")}</div>
<div class="st-legend">{badge(*ST_OK[:2], ST_OK[2])}{badge(*ST_SOON[:2], ST_SOON[2])}</div></div>
<div class="st-rows">{ph}</div>
{extra}
</div></section>
<section class="st-sec alt"><div class="wrap">
<div class="sec-head"><div><div class="kicker">COMMON QUESTIONS</div>{t("よくある質問から探す", "Tìm theo câu hỏi thường gặp", "h2")}</div>{t("HR担当者からよく出る質問と、答えが見つかる場所です。", "Những câu hỏi người làm HR hay gặp và nơi tìm câu trả lời.", "p")}</div>
<div class="st-qs">{qh}</div>
</div></section>
<section class="st-sec"><div class="wrap">
<div class="sec-head"><div><div class="kicker">HR AREAS</div>{t("HRの分野ごとの対応状況", "Mức hỗ trợ theo lĩnh vực HR", "h2")}</div>{t("法令にかかわる分野を中心に扱っています。扱っていない分野も、正直にお示しします。", "Chúng tôi tập trung vào các lĩnh vực liên quan đến pháp luật. Lĩnh vực chưa hỗ trợ cũng được ghi rõ.", "p")}</div>
<div class="st-areas">{ah}</div>
</div></section>
<section class="st-sec alt"><div class="wrap">
<div class="sec-head"><div><div class="kicker">GET STARTED</div>{t("まずは、この3つから", "Bắt đầu với 3 bước", "h2")}</div>{t("登録はいりません。入力した内容は、お使いのブラウザの中だけで処理します。", "Không cần đăng ký. Dữ liệu nhập chỉ được xử lý trong trình duyệt của bạn.", "p")}</div>
<div class="st-steps">{sh}</div>
<p class="st-note">{ic("check", 15, "#4A5656", 2.4)}{t(f"もとにした資料：SPACE AスタッフによるHR担当者の業務と悩みの調査（2026年12月）。最終更新 {UPDATED}。掲載内容は一般的な情報で、法的助言ではありません。最終的な判断と責任はご利用の会社にあります。「準備中」の機能は、内容や時期が変わることがあります。", f"Tài liệu tham khảo: khảo sát của nhân viên SPACE A về công việc và khó khăn của người làm HR (12/2026). Cập nhật {UPDATED}. Nội dung là thông tin chung, không phải tư vấn pháp lý. Quyết định cuối cùng và trách nhiệm thuộc về doanh nghiệp sử dụng. Các chức năng “đang chuẩn bị” có thể thay đổi nội dung và thời gian.")}</p>
</div></section>"""
    return page("はじめての方へ", "Dành cho người mới", body, "start/index.html",
                "ベトナムのHR担当者のよくある悩みと、このサイトでできること（法令の情報・最新の法令・ツール・書式）をまとめました。",
                "Những khó khăn thường gặp của người làm HR tại Việt Nam và những gì trang này giúp được (thông tin pháp luật, văn bản mới, công cụ, biểu mẫu).")


# ---------- ツール一覧（2026-12-30） ----------
TOOL_MORE = {  # ツール一覧のカードに書く「できること」（日・越）
    "tools/check/index.html": [("10の質問に答えるだけ", "Chỉ cần trả lời 10 câu"), ("見るべきテーマ・期限・会社がやること", "Chủ đề, thời hạn, việc cần làm")],
    "tools/impact/index.html": [("新しい法令ごとに「対応する／確認／対象外」", "Mỗi văn bản mới: cần xử lý / kiểm tra / không áp dụng"), ("対応の記録と報告書（日越）", "Ghi tình trạng xử lý và báo cáo (song ngữ)")],
    "tools/calc/index.html": [("最低賃金・手取りと会社負担・残業代と深夜・退職手当", "Lương tối thiểu · thực nhận và chi phí DN · làm thêm, ban đêm · trợ cấp thôi việc"), ("最新の法令の数字で計算", "Tính theo số liệu pháp luật mới nhất")],
    "tools/rules/index.html": [("祝日13日・最低賃金・個人データ・安全衛生など19項目", "19 mục: 13 ngày lễ, lương tối thiểu, dữ liệu cá nhân, ATVSLĐ…"), ("直す書類ごとに絞り込み、施行日も表示", "Lọc theo văn bản cần sửa, có ngày hiệu lực")],
    "tools/payroll/index.html": [("1人分は手入力、全員分はExcelから貼り付け", "1 người thì nhập tay, cả công ty thì dán từ Excel"), ("問題のある人だけを一覧に、CSVで保存", "Chỉ hiện người có vấn đề, lưu CSV")],
    "tools/onboard/index.html": [("試用期間・社会保険・個人データの同意・予告期間・退職手当", "Thử việc · BHXH · đồng ý dữ liệu · báo trước · trợ cấp thôi việc"), ("試用期間の終わりと予告期間の目安の日も出る", "Có ngày dự kiến hết thử việc và hết báo trước")],
    "tools/calendar/index.html": [("期限は毎年自動で計算、休日なら前倒しの日も", "Tự tính hạn mỗi năm, có ngày nộp sớm khi rơi vào ngày nghỉ"), ("自社の条件で絞り込み、.icsで自分のカレンダーへ", "Lọc theo DN, thêm vào lịch của bạn bằng .ics")],
    "tools/docs/index.html": [("同意書・通知書・付属書など10種", "10 mẫu: đồng ý, thông báo, phụ lục…"), ("日越の対訳とベトナムの書式（A4）", "Song ngữ và thể thức Việt Nam (A4)")],
}


def tools_index_page():
    groups = [("know", "まず、自社に関係することを知る", "Trước tiên, biết điều gì liên quan đến DN"),
              ("calc", "賃金を計算・確認する", "Tính và kiểm tra tiền lương"),
              ("do", "期限を守り、書類をつくる", "Đúng hạn và soạn văn bản")]
    sec = ""
    for g, gja, gvi in groups:
        cards = ""
        for x in [y for y in TOOL_LIST if y[6] == g]:
            more = "".join(f'<li>{ic("check", 15, "#279F9F", 2.4)}{t(a, b)}</li>' for a, b in TOOL_MORE.get(x[0], []))
            cards += (f'<a class="ti-card" href="../{x[0]}"><span class="ib">{ic(x[1], 26, "#FFFFFF")}</span>'
                      f'<span class="tx">{t(x[2], x[3], "b")}{t(x[4], x[5], "span", " class=lead")}<ul>{more}</ul></span>'
                      f'<span class="go">{t("使う", "Dùng")}{ic("arrow", 16, "#336666", 2.2)}</span></a>')
        sec += f'<div class="ti-group">{t(gja, gvi, "h2")}<div class="ti-grid">{cards}</div></div>'
    body = f"""<div class="page-head"><div class="wrap"><div class="kicker">TOOLS &amp; TEMPLATES</div>
{t("ツール・書式", "Công cụ · Biểu mẫu", "h1")}
{t("すべて無料で、登録はいりません。入力した内容はお使いのブラウザの中だけで処理し、SPACE Aには送られません。", "Tất cả đều miễn phí, không cần đăng ký. Dữ liệu nhập chỉ xử lý trong trình duyệt của bạn, không gửi cho SPACE A.", "p", ' class="sub"')}
</div></div>
<section class="pad"><div class="wrap">{sec}
<p class="st-note">{ic("check", 15, "#4A5656", 2.4)}{t(f"計算と判定は公開されている法令にもとづく目安で、法的助言ではありません。最終的な判断と責任はご利用の会社にあります。最終更新 {UPDATED}。", f"Kết quả tính và đánh giá là tham khảo dựa trên văn bản pháp luật đã công bố, không phải tư vấn pháp lý. Quyết định cuối cùng và trách nhiệm thuộc về doanh nghiệp sử dụng. Cập nhật {UPDATED}.")}</p>
</div></section>"""
    return page("ツール・書式", "Công cụ · Biểu mẫu", body, "tools/index.html",
                "ベトナムのHR担当者向けの無料ツール：自社チェック・改正の影響チェック・給与チェック・手取りと残業代の計算・HRカレンダー・書類のかんたん作成。",
                "Công cụ miễn phí cho người làm HR tại Việt Nam: tự kiểm tra, kiểm tra ảnh hưởng, lương tối thiểu, công cụ tính, lịch HR, lập văn bản nhanh.")


# ---------- HRカレンダー（通年・2026-12-30） ----------
# データは content/tools/calendar.json（法令DB「義務・期限一覧」「HR年間カレンダー2027」の確定分と、公開済みの報告）。
# 期限の日付はブラウザで毎年計算し、土日・祝日に当たるときは前の営業日に前倒しして表示する。
CALDATA = json.loads((ROOT / "content" / "tools" / "calendar.json").read_text(encoding="utf-8"))


def calendar_page(updates):
    L = lambda ja, vi: ja if LANG == "ja" else vi
    laws = [{"id": d["id"], "eff": d["effective"], "ja": d["title_ja"], "vi": d["title_vi"]}
            for d in updates if d.get("approved") is True and d.get("effective")]
    data = json.dumps({"c": CALDATA, "laws": laws, "lang": LANG}, ensure_ascii=False)
    conds = [("size10", "従業員10人以上", "Từ 10 người lao động"), ("foreign", "外国人を雇っている", "Có lao động nước ngoài"),
             ("ot", "残業がある", "Có làm thêm giờ"), ("ot_over", "年200時間を超える残業がある", "Có làm thêm trên 200 giờ/năm"),
             ("not_sme", "中小企業ではない", "Không phải DN nhỏ và vừa"), ("fire", "消防（PCCC）の対象施設", "Thuộc danh mục quản lý PCCC"),
             ("dispatch", "労働者派遣の許可がある", "Có giấy phép cho thuê lại lao động")]
    condh = "".join(f'<label class="hc-cb"><input type="checkbox" data-c="{k}"><span>{t(a, b)}</span></label>' for k, a, b in conds)
    types = [("pay", "納付・申告", "Đóng · kê khai"), ("report", "報告", "Báo cáo"), ("law", "法改正", "Văn bản mới"), ("holiday", "祝日", "Ngày lễ")]
    typeh = "".join(f'<button type="button" class="hc-ty t-{k}" data-t="{k}" aria-pressed="true">{t(a, b)}</button>' for k, a, b in types)
    body = f"""<div class="page-head"><div class="wrap"><div class="kicker">HR CALENDAR</div>
{t("HRカレンダー", "Lịch HR", "h1")}
{t("社会保険の納付、行政への報告、祝日、法改正の施行日を、1年分まとめて確かめられます。期限の日付は毎年自動で計算し、土日・祝日に当たるときは前倒しの日も表示します。", "Xem trong một năm các hạn đóng BHXH, báo cáo hành chính, ngày lễ và ngày văn bản mới có hiệu lực. Hạn được tự động tính theo từng năm; nếu rơi vào thứ Bảy, Chủ nhật, ngày lễ thì hiện cả ngày nên nộp sớm.", "p", ' class="sub"')}
<div class="hc-kpis" id="hcKpi"></div>
</div></div>
<section class="pad"><div class="wrap hc">
<div class="hc-bar">
<div class="hc-row"><span class="hc-lab">{t("表示する期間", "Khoảng thời gian")}</span>
<select id="hcRange"><option value="3">{t("これから3か月", "3 tháng tới")}</option><option value="6">{t("これから6か月", "6 tháng tới")}</option><option value="12" selected>{t("これから12か月", "12 tháng tới")}</option></select>
<span class="hc-lab" style="margin-left:8px">{t("種類", "Loại")}</span><div class="hc-tys">{typeh}</div></div>
<details class="hc-cond" id="hcCond"><summary>{t("自社の条件で絞り込む", "Lọc theo điều kiện của DN")} <span id="hcCondSum" class="hc-sum"></span></summary>
<p class="hc-hint" id="hcFrom"></p>
<div class="hc-cbs">{condh}</div>
<label class="hc-cb hide"><input type="checkbox" id="hcHide"><span>{t("対象外を隠す", "Ẩn mục không áp dụng")}</span></label>
</details>
<div class="hc-acts"><button type="button" class="btn btn-line" id="hcIcs">{t("カレンダーに追加（.ics）", "Thêm vào lịch (.ics)")}</button><button type="button" class="btn btn-line" id="hcPrint">{t("印刷する", "In")}</button></div>
<p class="hc-hint">{ic("lock", 14, "#4A5656")} {t(".icsファイルはGoogleカレンダー・Outlook・iPhoneのカレンダーに読み込めます。「提出済み」の記録は、このブラウザの中だけに保存します。", "Tệp .ics nhập được vào Google Calendar, Outlook, lịch iPhone. Ghi chú “đã nộp” chỉ lưu trong trình duyệt này.")}</p>
</div>
<div id="hcOver"></div>
<div id="hcList"></div>
<h2 class="hc-h2">{t("状況に応じて行う手続き", "Thủ tục thực hiện khi phát sinh")}</h2>
<p class="hc-hint">{t("日付は決まっていませんが、きっかけがあったら期限内に行う手続きです。", "Không có ngày cố định, nhưng phải làm đúng hạn khi phát sinh.")}</p>
<div class="hc-evs" id="hcEv"></div>
<div class="hc-note">{t("根拠：法令データベース「義務・期限一覧」と「HR年間カレンダー」の確定分、労働法典2019、政令145/2020、社会保険法2024ほか（各行に記載）。", "Căn cứ: phần đã xác nhận của “Danh sách nghĩa vụ, thời hạn” và “Lịch HR năm” trong CSDL pháp luật, BLLĐ 2019, Nghị định 145/2020, Luật BHXH 2024… (ghi ở từng dòng).")}<br>
{t("「〜より前」の期限は、その前日を期限として表示しています。祝日は政府の発表で変わることがあり、2028年以降の祝日はまだ登録していないため、前倒しは土日だけで計算します。省・市ごとに決まる期限は日付を出していません。税の期限が休日に当たる場合の扱いは、税務署の案内で確認してください。", "Hạn “trước ngày X” được hiển thị là ngày liền trước. Ngày lễ có thể thay đổi theo công bố của Chính phủ; ngày lễ từ 2028 chưa được nhập nên việc tính sớm chỉ dựa trên thứ Bảy, Chủ nhật. Hạn do từng tỉnh/thành quy định không hiện ngày. Hạn thuế rơi vào ngày nghỉ, vui lòng xem hướng dẫn của cơ quan thuế.")}<br>
{t("掲載内容は一般的な情報で、法的助言ではありません。最終的な判断と提出の責任はご利用の会社にあります。", "Nội dung là thông tin chung, không phải tư vấn pháp lý. Quyết định và trách nhiệm nộp hồ sơ thuộc về doanh nghiệp sử dụng.")} {t("最終更新 " + UPDATED, "Cập nhật " + UPDATED)}</div>
</div></section>
<script>
(function(){{
var D={data}, C=D.c, J=D.lang==='ja', K='spacea_cal';
function T(a,b){{return J?a:b}}
var S={{c:{{}},d:{{}},range:'12',ty:{{pay:1,report:1,law:1,holiday:1}},hide:false}};
try{{var o=JSON.parse(localStorage.getItem(K)||'null');if(o)S=Object.assign(S,o)}}catch(e){{}}
function save(){{try{{localStorage.setItem(K,JSON.stringify(S))}}catch(e){{}}}}
// 自社チェック・改正の影響チェックの答えから条件を初めに入れる
var A=null,from='';
try{{var im=JSON.parse(localStorage.getItem('spacea_impact')||'null');if(im&&im.a&&Object.keys(im.a).length){{A=im.a;from='impact'}}}}catch(e){{}}
try{{if(!A){{var ck=JSON.parse(sessionStorage.getItem('spacea_check')||'null');if(ck){{A=ck;from='check'}}}}}}catch(e){{}}
if(A&&!S.cInit){{S.c={{size10:A.size&&A.size!=='s1',foreign:A.foreign==='y',ot:A.ot==='y'||A.ot==='over',ot_over:A.ot==='over',not_sme:A.sme==='n'}};S.cInit=1;save()}}
document.getElementById('hcFrom').textContent=A?T('自社チェックの答えから入れました。違うところは直してください。','Đã điền từ câu trả lời tự kiểm tra. Hãy sửa nếu chưa đúng.'):T('自社チェックに答えると、ここが自動で入ります。','Nếu trả lời tự kiểm tra, phần này sẽ tự điền.');
function pad(n){{return (n<10?'0':'')+n}}
function iso(d){{return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())}}
function mk(y,m,d){{return new Date(y,m-1,d)}}
var WJ=['日','月','火','水','木','金','土'],WV=['CN','T2','T3','T4','T5','T6','T7'];
function wd(d){{return J?WJ[d.getDay()]:WV[d.getDay()]}}
function md(d){{return J?(d.getMonth()+1)+'月'+d.getDate()+'日':pad(d.getDate())+'/'+pad(d.getMonth()+1)}}
function off(d){{var y=String(d.getFullYear()),k=pad(d.getMonth()+1)+'-'+pad(d.getDate());return d.getDay()===0||d.getDay()===6||((C.shift_days[y]||[]).indexOf(k)>=0)}}
function earlier(d){{var x=new Date(d);while(off(x))x.setDate(x.getDate()-1);return x}}
var now=new Date();now.setHours(0,0,0,0);
function build(){{
  var end=new Date(now);end.setMonth(end.getMonth()+(+S.range));var start=new Date(now);start.setDate(start.getDate()-45);
  var out=[];
  C.rules.forEach(function(r){{
    var ty=r.type==='tax'?'pay':r.type;
    if(r.rec==='monthly'){{
      for(var y=now.getFullYear()-1;y<=now.getFullYear()+1;y++)for(var m=1;m<=12;m++){{
        var legal=mk(y,m+1,0), due=earlier(legal), pm=m===1?12:m-1;
        out.push({{r:r,ty:ty,legal:legal,due:due,per:T(pm+'月分','tháng '+pm)}});
      }}
    }}else{{
      for(var y2=now.getFullYear()-1;y2<=now.getFullYear()+1;y2++)r.dates.forEach(function(x){{
        var p=x[0].split('-'),legal=mk(y2,+p[0],+p[1]),base=new Date(legal);if(r.before)base.setDate(base.getDate()-1);
        var due=r.noshift?base:earlier(base),yr=/^前年/.test(x[1])?y2-1:y2;
        out.push({{r:r,ty:ty,legal:legal,due:due,before:r.before,per:J?(function(l){{return yr+'年'+(l==='分'?'分':' '+l)}})(x[1].replace(/^前年の?/,'')):x[2].replace(/ trước$/,'')+' '+yr}});
      }});
    }}
  }});
  Object.keys(C.holidays).forEach(function(y){{C.holidays[y].forEach(function(h){{var p=h[0].split('-'),d=mk(+y,+p[0],+p[1]);
    out.push({{hol:1,ty:'holiday',due:d,legal:d,ja:h[1],vi:h[2],tip:h[3]?[h[3],h[4]||h[3]]:null}})}})}});
  D.laws.forEach(function(l){{var p=l.eff.split('-'),d=mk(+p[0],+p[1],+p[2]);out.push({{law:l,ty:'law',due:d,legal:d}})}});
  C.province.forEach(function(r){{for(var y=now.getFullYear();y<=now.getFullYear()+1;y++)r.months.forEach(function(m){{
    out.push({{prov:r,ty:'report',due:mk(y,m,1),legal:mk(y,m,1),nodate:1}})}})}});
  return out.filter(function(x){{return x.due>=start&&x.due<=end}}).sort(function(a,b){{return a.due-b.due||(a.hol?-1:0)}});
}}
function applies(x){{var c=x.r&&x.r.cond;return !c||!!S.c[c]}}
function key(x){{return (x.r?x.r.id:x.prov?x.prov.id:'')+'_'+iso(x.due)}}
function esc(s){{var d=document.createElement('div');d.textContent=s==null?'':s;return d.innerHTML}}
function tyLab(t){{return {{pay:T('納付・申告','Đóng · kê khai'),report:T('報告','Báo cáo'),law:T('法改正','Văn bản mới'),holiday:T('祝日','Ngày lễ')}}[t]}}
function row(x,sm){{
  var ok=applies(x),done=!!S.d[key(x)],past=x.due<now&&!x.nodate,cls='hc-it ty-'+x.ty+(ok?'':' na')+(done?' done':'')+(past&&!done&&ok&&!x.hol&&!x.law?' late':'');
  var title,sub='',tip='',acts='',meta='';
  if(x.hol){{title=T(x.ja,x.vi);if(x.tip)tip=T(x.tip[0],x.tip[1])}}
  else if(x.law){{title=T(x.law.ja,x.law.vi);acts='<a class="hc-a" href="../../updates/'+x.law.id+'.html">'+T('速報を読む','Đọc tin')+' →</a>';meta=T('施行日','Ngày hiệu lực')}}
  else if(x.prov){{title=T(x.prov.ja,x.prov.vi);tip=T(x.prov.note[0],x.prov.note[1]);sub=T('根拠：','Căn cứ: ')+esc(T(x.prov.basis,x.prov.basisV))+' ・ <a href="'+x.prov.src+'" rel="noopener" target="_blank">'+T('出典','Nguồn')+'</a>'}}
  else{{var r=x.r;title=T(r.ja,r.vi)+'<span class="hc-per">'+(J?'（'+esc(x.per)+'）':' ('+esc(x.per)+')')+'</span>';
    sub=T('対象：','Đối tượng: ')+esc(T(r.who[0],r.who[1]))+' ・ '+T('根拠：','Căn cứ: ')+esc(T(r.basis,r.basisV))+' ・ <a href="'+r.src+'" rel="noopener" target="_blank">'+T('出典','Nguồn')+'</a>';
    if(r.tip)tip=T(r.tip[0],r.tip[1]);
    var ld=x.before?(function(){{var b=new Date(x.legal);return b}})():x.legal;
    if(x.before||+x.due!==+x.legal){{meta=(x.before?T(md(x.legal)+'より前','Trước '+md(x.legal)):T('期限 '+md(x.legal)+'（'+wd(x.legal)+'）','Hạn '+md(x.legal)+' ('+wd(x.legal)+')'))+(+x.due!==+(x.before?new Date(x.legal.getTime()-864e5):x.legal)?T(' → 休日のため前倒し',' → ngày nghỉ nên nộp sớm'):'')}}
    if(r.noshift&&off(x.due))meta=T('休日に当たる。扱いは税務署の案内で確認','Rơi vào ngày nghỉ, xem hướng dẫn của cơ quan thuế');
  }}
  if(!x.hol&&!x.law)acts='<label class="hc-done"><input type="checkbox" data-k="'+key(x)+'"'+(done?' checked':'')+'>'+T('済み','Đã xong')+'</label>'+acts;
  var date=x.nodate?'<span class="hc-d nod"><b>'+T('各省','Tỉnh')+'</b><small>'+T('通知を確認','Xem văn bản')+'</small></span>':'<span class="hc-d">'+(sm?'<small>'+(J?(x.due.getMonth()+1)+'月':'Th'+(x.due.getMonth()+1))+'</small>':'')+'<b>'+x.due.getDate()+'</b><small>'+wd(x.due)+'</small></span>';
  return '<div class="'+cls+'">'+date+'<div class="hc-x"><div class="hc-tg"><span class="hc-chip c-'+x.ty+'">'+tyLab(x.ty)+'</span>'+(ok?'':'<span class="hc-chip na">'+T('対象外','Không áp dụng')+'</span>')+(meta?'<span class="hc-meta">'+meta+'</span>':'')+'</div><b class="hc-t">'+title+'</b>'+(tip?'<p class="hc-tip">'+esc(tip)+'</p>':'')+(sub?'<p class="hc-sub">'+sub+'</p>':'')+'</div><div class="hc-ac">'+acts+'</div></div>';
}}
var ALL=[];
function draw(){{
  ALL=build();
  var vis=ALL.filter(function(x){{return S.ty[x.ty]&&(!S.hide||applies(x))}});
  var over=vis.filter(function(x){{return x.due<now&&!x.nodate&&!x.hol&&!x.law&&applies(x)&&!S.d[key(x)]}});
  var up=vis.filter(function(x){{return x.due>=now||x.nodate}});
  document.getElementById('hcOver').innerHTML=over.length?'<div class="hc-ovb"><h2>'+T('期限を過ぎて「済み」になっていないもの','Đã quá hạn nhưng chưa đánh dấu “đã xong”')+' ('+over.length+')</h2>'+over.map(function(x){{return row(x,1)}}).join('')+'</div>':'';
  var html='',cur='';
  up.forEach(function(x){{var mkey=x.due.getFullYear()+'-'+x.due.getMonth();if(mkey!==cur){{if(cur)html+='</div>';cur=mkey;html+='<h2 class="hc-m">'+(J?x.due.getFullYear()+'年'+(x.due.getMonth()+1)+'月':'Tháng '+(x.due.getMonth()+1)+'/'+x.due.getFullYear())+'</h2><div class="hc-mon">'}}html+=row(x,0)}});
  if(cur)html+='</div>';
  document.getElementById('hcList').innerHTML=html||'<p class="hc-hint">'+T('表示するものがありません。種類や期間を変えてください。','Không có mục nào. Hãy đổi loại hoặc khoảng thời gian.')+'</p>';
  // KPI
  var app=ALL.filter(function(x){{return !x.hol&&!x.law&&!x.nodate&&applies(x)}});
  var in30=app.filter(function(x){{var d=(x.due-now)/864e5;return d>=0&&d<=30&&!S.d[key(x)]}});
  var nx=app.filter(function(x){{return x.due>=now&&!S.d[key(x)]}})[0];
  var od=app.filter(function(x){{return x.due<now&&!S.d[key(x)]}}).length;
  document.getElementById('hcKpi').innerHTML='<div class="hc-k"><b>'+in30.length+'</b><span>'+T('30日以内の期限','Hạn trong 30 ngày')+'</span></div><div class="hc-k'+(od?' al':'')+'"><b>'+od+'</b><span>'+T('期限を過ぎて未チェック','Quá hạn chưa đánh dấu')+'</span></div><div class="hc-k wide"><b>'+(nx?md(nx.due)+'（'+wd(nx.due)+'）':'—')+'</b><span>'+(nx?T('次の期限：','Hạn tiếp theo: ')+esc(T(nx.r.ja,nx.r.vi)):'')+'</span></div>';
  // 条件
  var on=Object.keys(S.c).filter(function(k){{return S.c[k]}}).length;
  document.getElementById('hcCondSum').textContent=T(on+'件を選択中',on+' mục đã chọn');
  document.querySelectorAll('[data-c]').forEach(function(e){{e.checked=!!S.c[e.dataset.c]}});
  document.getElementById('hcHide').checked=!!S.hide;
  document.querySelectorAll('.hc-ty').forEach(function(b){{b.setAttribute('aria-pressed',S.ty[b.dataset.t]?'true':'false')}});
  document.getElementById('hcRange').value=S.range;
  // 状況に応じた手続き
  document.getElementById('hcEv').innerHTML=C.events.map(function(e){{var ok=!e.cond||S.c[e.cond];if(S.hide&&!ok)return '';return '<div class="hc-ev'+(ok?'':' na')+'"><b>'+esc(T(e.ja,e.vi))+'</b><span>'+esc(T(e.when[0],e.when[1]))+'</span><small>'+T('根拠：','Căn cứ: ')+esc(T(e.basis,e.basisV))+'</small>'+(ok?'':'<em>'+T('対象外','Không áp dụng')+'</em>')+'</div>'}}).join('');
}}
document.addEventListener('change',function(e){{var t=e.target;
  if(t.dataset.k){{if(t.checked)S.d[t.dataset.k]=1;else delete S.d[t.dataset.k];save();draw()}}
  else if(t.dataset.c){{S.c[t.dataset.c]=t.checked;S.cInit=1;save();draw()}}
  else if(t.id==='hcHide'){{S.hide=t.checked;save();draw()}}
  else if(t.id==='hcRange'){{S.range=t.value;save();draw()}}
}});
document.querySelectorAll('.hc-ty').forEach(function(b){{b.addEventListener('click',function(){{S.ty[b.dataset.t]=S.ty[b.dataset.t]?0:1;save();draw()}})}});
document.getElementById('hcPrint').addEventListener('click',function(){{window.print()}});
document.getElementById('hcIcs').addEventListener('click',function(){{
  var items=ALL.filter(function(x){{return x.due>=now&&!x.nodate&&S.ty[x.ty]&&applies(x)}});
  function d8(d){{return d.getFullYear()+pad(d.getMonth()+1)+pad(d.getDate())}}
  function tx(s){{return String(s).replace(/\\\\/g,'\\\\\\\\').replace(/[,;]/g,function(c){{return '\\\\'+c}}).replace(/\\n/g,'\\\\n')}}
  var L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//HR Hands//HR calendar//'+(J?'JA':'VI'),'CALSCALE:GREGORIAN','X-WR-CALNAME:'+T('HRカレンダー','Lịch HR')];
  items.forEach(function(x){{var nd=new Date(x.due);nd.setDate(nd.getDate()+1);
    var sum=x.hol?T(x.ja,x.vi):x.law?T('施行：','Hiệu lực: ')+T(x.law.ja,x.law.vi):T(x.r.ja,x.r.vi)+'（'+x.per+'）';
    var desc=x.r?T('根拠：','Căn cứ: ')+T(x.r.basis,x.r.basisV)+'\\n'+x.r.src:'';
    L.push('BEGIN:VEVENT','UID:'+key(x)+(x.hol?'hol'+d8(x.due):'')+(x.law?x.law.id:'')+'@hr-insight','DTSTAMP:'+d8(now)+'T000000Z','DTSTART;VALUE=DATE:'+d8(x.due),'DTEND;VALUE=DATE:'+d8(nd),'SUMMARY:'+tx(sum),'DESCRIPTION:'+tx(desc),'END:VEVENT')}});
  L.push('END:VCALENDAR');
  var b=new Blob([L.join('\\r\\n')],{{type:'text/calendar'}}),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='hr-calendar.ics';document.body.appendChild(a);a.click();a.remove();
}});
draw();
}})();
</script>"""
    return page("HRカレンダー（1年分の期限・祝日・法改正）", "Lịch HR (hạn, ngày lễ, văn bản mới trong 1 năm)", body, "tools/calendar/index.html",
                "ベトナムの社会保険の納付、行政への報告、祝日、法改正の施行日を1年分まとめたHRカレンダー。自社の条件で絞り込み、.icsで自分のカレンダーに追加できます。",
                "Lịch HR tổng hợp trong một năm hạn đóng BHXH, báo cáo hành chính, ngày lễ và ngày văn bản mới có hiệu lực tại Việt Nam. Lọc theo điều kiện DN, thêm vào lịch bằng tệp .ics.")


# ---------- 入社・退職のチェックリスト（2026-12-30） ----------
ONBOARD = json.loads((ROOT / "content" / "tools" / "onboard.json").read_text(encoding="utf-8"))


def onboard_page():
    data = json.dumps({"o": ONBOARD, "lang": LANG}, ensure_ascii=False)
    body = f"""<div class="page-head"><div class="wrap"><div class="kicker">ONBOARDING &amp; OFFBOARDING</div>
{t("入社・退職のチェックリスト", "Danh sách kiểm tra khi vào làm và nghỉ việc", "h1")}
{t("人が入るとき・辞めるときにやることを、順番どおりに確かめられます。自社の条件に合わせて項目が変わり、試用期間の終わりや予告期間の目安の日も出ます。", "Kiểm tra theo thứ tự những việc cần làm khi có người vào làm hoặc nghỉ việc. Mục sẽ thay đổi theo điều kiện của DN, kèm ngày dự kiến hết thử việc và hết thời hạn báo trước.", "p", ' class="sub"')}
</div></div>
<section class="pad"><div class="wrap ob">
<div class="ob-tabs" role="tablist"><button type="button" role="tab" id="obJ" aria-selected="true">{t("入社のとき", "Khi vào làm")}</button><button type="button" role="tab" id="obL" aria-selected="false">{t("退職のとき", "Khi nghỉ việc")}</button></div>
<div class="ob-grid">
<aside class="ob-side">
<div class="ob-box" id="obCondJ"><b>{t("この人の条件", "Điều kiện của người này")}</b>
<label class="ob-cb"><input type="checkbox" data-c="prob" checked><span>{t("試用期間を置く", "Có thử việc")}</span></label>
<label class="ob-cb"><input type="checkbox" data-c="econ"><span>{t("電子の労働契約を使う", "Dùng hợp đồng lao động điện tử")}</span></label>
<label class="ob-cb"><input type="checkbox" data-c="foreign"><span>{t("外国人", "Người nước ngoài")}</span></label>
<label class="ob-cb"><input type="checkbox" data-c="size10" checked><span>{t("会社の従業員が10人以上", "DN có từ 10 người lao động")}</span></label>
<label class="ob-l">{t("入社日", "Ngày vào làm")}<input type="date" id="obStart"></label>
<label class="ob-l">{t("職の区分（試用期間の上限）", "Loại công việc (mức thử việc tối đa)")}<select id="obCat">
<option value="180">{t("企業の管理者（180日まで）", "Quản lý DN (≤180 ngày)")}</option>
<option value="60" selected>{t("短大卒以上が要る職（60日まで）", "Cần trình độ cao đẳng trở lên (≤60 ngày)")}</option>
<option value="30">{t("中級・技術職（30日まで）", "Trung cấp, kỹ thuật (≤30 ngày)")}</option>
<option value="6">{t("その他（6営業日まで）", "Công việc khác (≤6 ngày làm việc)")}</option></select></label>
</div>
<div class="ob-box" id="obCondL" hidden><b>{t("この人の条件", "Điều kiện của người này")}</b>
<label class="ob-l">{t("契約の種類", "Loại hợp đồng")}<select id="obCt">
<option value="45">{t("期間の定めのない契約（予告45日）", "Không xác định thời hạn (báo trước 45 ngày)")}</option>
<option value="30">{t("12〜36か月の契約（予告30日）", "12–36 tháng (báo trước 30 ngày)")}</option>
<option value="3">{t("12か月未満の契約（予告3営業日）", "Dưới 12 tháng (báo trước 3 ngày làm việc)")}</option></select></label>
<label class="ob-l">{t("予告した日", "Ngày báo trước")}<input type="date" id="obNotice"></label>
</div>
<div class="ob-box"><div class="ob-prog"><span id="obPct">0%</span><i><b id="obBar"></b></i></div>
<div class="ob-acts"><button type="button" class="btn btn-line" id="obCopy">{t("一覧をコピー", "Sao chép danh sách")}</button><button type="button" class="btn btn-line" id="obPrint">{t("印刷する", "In")}</button><button type="button" class="ob-reset" id="obReset">{t("チェックを消す", "Xóa đánh dấu")}</button></div>
<p class="hc-hint">{ic("lock", 14, "#4A5656")} {t("名前は入れません。チェックはこのブラウザの中だけに保存します。", "Không nhập tên. Dấu kiểm chỉ lưu trong trình duyệt này.")}</p></div>
</aside>
<div class="ob-main" id="obList"></div>
</div>
<div class="hc-note">{t("根拠：労働法典2019、政令145/2020、政令158/2025、政令318/2025、法91/2025ほか（各項目に記載）。内容は承認済みの実務の解説と、法令データベース「義務・期限一覧」の確定分から作っています。", "Căn cứ: BLLĐ 2019, Nghị định 145/2020, 158/2025, 318/2025, Luật 91/2025… (ghi ở từng mục). Nội dung lấy từ các bài hướng dẫn đã duyệt và phần đã xác nhận của “Danh sách nghĩa vụ, thời hạn”.")}<br>
{t("試用期間の終わりと予告期間の日付は、暦日で数えた目安です（営業日の場合は自社の営業日で数えてください）。掲載内容は一般的な情報で、法的助言ではありません。最終的な判断と責任はご利用の会社にあります。", "Ngày hết thử việc và hết thời hạn báo trước là ngày dự kiến tính theo ngày lịch (với ngày làm việc, hãy tính theo ngày làm việc của DN). Nội dung là thông tin chung, không phải tư vấn pháp lý. Quyết định và trách nhiệm cuối cùng thuộc về doanh nghiệp sử dụng.")} {t("最終更新 " + UPDATED, "Cập nhật " + UPDATED)}</div>
</div></section>
<script>
(function(){{
var D={data},O=D.o,J=D.lang==='ja',K='spacea_onboard',up='../../';
function T(a,b){{return J?a:b}}
var S={{m:'join',c:{{prob:true,econ:false,foreign:false,size10:true}},d:{{}},start:'',cat:'60',ct:'45',notice:''}};
try{{var o=JSON.parse(localStorage.getItem(K)||'null');if(o)S=Object.assign(S,o)}}catch(e){{}}
try{{var im=JSON.parse(localStorage.getItem('spacea_impact')||'null'),A=(im&&im.a)||JSON.parse(sessionStorage.getItem('spacea_check')||'null');if(A&&!S.cInit){{if(A.size)S.c.size10=A.size!=='s1';S.cInit=1}}}}catch(e){{}}
function save(){{try{{localStorage.setItem(K,JSON.stringify(S))}}catch(e){{}}}}
function esc(s){{var d=document.createElement('div');d.textContent=s==null?'':s;return d.innerHTML}}
function addDays(iso,n){{var p=iso.split('-'),d=new Date(+p[0],p[1]-1,+p[2]);d.setDate(d.getDate()+n);return d}}
var WJ=['日','月','火','水','木','金','土'],WV=['CN','T2','T3','T4','T5','T6','T7'];
function fmt(d){{return J?d.getFullYear()+'年'+(d.getMonth()+1)+'月'+d.getDate()+'日（'+WJ[d.getDay()]+'）':('0'+d.getDate()).slice(-2)+'/'+('0'+(d.getMonth()+1)).slice(-2)+'/'+d.getFullYear()+' ('+WV[d.getDay()]+')'}}
function list(){{return (S.m==='join'?O.join:O.leave)}}
function vis(it){{return !it.cond||S.c[it.cond]}}
function extra(it){{
  if(it.probcalc){{if(S.cat==='6')return T('上限は6営業日。終わりの日は自社の営業日で数える','Tối đa 6 ngày làm việc; ngày kết thúc tính theo ngày làm việc của DN');
    if(!S.start)return T('入社日を入れると、試用期間の終わりの上限の目安が出ます','Nhập ngày vào làm để thấy ngày hết thử việc tối đa (dự kiến)');
    return T('試用期間の終わりの上限の目安：','Ngày hết thử việc tối đa (dự kiến): ')+fmt(addDays(S.start,+S.cat-1))}}
  if(it.noticecalc){{if(S.ct==='3')return T('予告は3営業日。自社の営業日で数える','Báo trước 3 ngày làm việc; tính theo ngày làm việc của DN');
    if(!S.notice)return T('予告した日を入れると、予告期間が終わる日の目安が出ます','Nhập ngày báo trước để thấy ngày hết thời hạn báo trước (dự kiến)');
    return T('予告期間が終わる日の目安：','Ngày hết thời hạn báo trước (dự kiến): ')+fmt(addDays(S.notice,+S.ct))}}
  return '';
}}
function draw(){{
  document.getElementById('obJ').setAttribute('aria-selected',S.m==='join');document.getElementById('obL').setAttribute('aria-selected',S.m==='leave');
  document.getElementById('obCondJ').hidden=S.m!=='join';document.getElementById('obCondL').hidden=S.m!=='leave';
  document.querySelectorAll('[data-c]').forEach(function(e){{e.checked=!!S.c[e.dataset.c]}});
  document.getElementById('obStart').value=S.start;document.getElementById('obCat').value=S.cat;document.getElementById('obCt').value=S.ct;document.getElementById('obNotice').value=S.notice;
  var tot=0,done=0,html='',n=0;
  list().forEach(function(g){{var its=g.items.filter(vis);if(!its.length)return;
    html+='<div class="ob-stage"><h2><span>'+(++n)+'</span>'+esc(T(g.stage[0],g.stage[1]))+'</h2>';
    its.forEach(function(it){{tot++;var ck=!!S.d[it.id];if(ck)done++;var ex=extra(it),dt=it.d&&it.d[0]?T(it.d[0],it.d[1]):'';
      var links='';if(it.tool)links+='<a class="ob-tool" href="'+up+it.tool[0]+'">'+esc(T(it.tool[1],it.tool[2]))+' →</a>';if(it.l)links+='<a class="ob-lk" href="'+up+it.l[0]+'">'+esc(T(it.l[1],it.l[2]))+' →</a>';
      html+='<label class="ob-it'+(ck?' done':'')+'"><input type="checkbox" data-k="'+it.id+'"'+(ck?' checked':'')+'><span class="ob-x"><b>'+esc(T(it.ja,it.vi))+'</b>'+(dt?'<span class="ob-d">'+esc(dt)+'</span>':'')+(ex?'<span class="ob-ex">'+esc(ex)+'</span>':'')+'<span class="ob-f"><small>'+T('根拠：','Căn cứ: ')+esc(it.b)+'</small>'+links+'</span></span></label>'}});
    html+='</div>'}});
  document.getElementById('obList').innerHTML=html;
  var pct=tot?Math.round(done*100/tot):0;document.getElementById('obPct').textContent=T('完了 ','Hoàn thành ')+done+' / '+tot+'（'+pct+'%）';document.getElementById('obBar').style.width=pct+'%';
}}
document.getElementById('obJ').addEventListener('click',function(){{S.m='join';save();draw()}});
document.getElementById('obL').addEventListener('click',function(){{S.m='leave';save();draw()}});
document.addEventListener('change',function(e){{var t=e.target;
  if(t.dataset.k){{if(t.checked)S.d[t.dataset.k]=1;else delete S.d[t.dataset.k]}}
  else if(t.dataset.c){{S.c[t.dataset.c]=t.checked;S.cInit=1}}
  else if(t.id==='obStart')S.start=t.value;else if(t.id==='obCat')S.cat=t.value;else if(t.id==='obCt')S.ct=t.value;else if(t.id==='obNotice')S.notice=t.value;else return;
  save();draw()}});
document.getElementById('obReset').addEventListener('click',function(){{list().forEach(function(g){{g.items.forEach(function(it){{delete S.d[it.id]}})}});save();draw()}});
document.getElementById('obPrint').addEventListener('click',function(){{window.print()}});
document.getElementById('obCopy').addEventListener('click',function(){{
  var L=[(S.m==='join'?T('【入社のチェックリスト】','[Danh sách kiểm tra khi vào làm]'):T('【退職のチェックリスト】','[Danh sách kiểm tra khi nghỉ việc]'))];
  list().forEach(function(g){{var its=g.items.filter(vis);if(!its.length)return;L.push('','■ '+T(g.stage[0],g.stage[1]));its.forEach(function(it){{var ex=extra(it);L.push((S.d[it.id]?'☑ ':'☐ ')+T(it.ja,it.vi)+(ex&&/[0-9]/.test(ex)&&(S.start||S.notice)?'（'+ex+'）':''))}})}});
  L.push('',T('※一般的な情報で、法的助言ではありません。最終的な判断と責任は会社にあります。','* Thông tin chung, không phải tư vấn pháp lý. Quyết định và trách nhiệm cuối cùng thuộc về DN.'));
  var txt=L.join('\\n'),b=document.getElementById('obCopy');
  (navigator.clipboard?navigator.clipboard.writeText(txt):Promise.reject()).then(function(){{b.textContent=T('コピーしました','Đã sao chép')}},function(){{var ta=document.createElement('textarea');ta.value=txt;document.body.appendChild(ta);ta.select();document.execCommand('copy');ta.remove();b.textContent=T('コピーしました','Đã sao chép')}});
  setTimeout(function(){{b.textContent=T('一覧をコピー','Sao chép danh sách')}},1800)}});
if(location.hash==='#leave')S.m='leave';
draw();
}})();
</script>"""
    return page("入社・退職のチェックリスト", "Danh sách kiểm tra khi vào làm và nghỉ việc", body, "tools/onboard/index.html",
                "ベトナムで人を採用するとき・辞めるときにやること（労働契約・試用期間・個人データの同意・社会保険・予告期間・退職手当）を順番に確かめるチェックリスト。",
                "Danh sách kiểm tra theo thứ tự khi tuyển dụng và khi nghỉ việc tại Việt Nam (hợp đồng, thử việc, đồng ý dữ liệu cá nhân, BHXH, báo trước, trợ cấp thôi việc).")


# ---------- 給与の一括チェック（2026-12-30） ----------
# 数字は承認済みの解説（A-001 最低賃金・A-004 社会保険・A-005 残業）と政令の額だけを使う。入力はブラウザの中だけ。
PAYROLL = {"mw": {"2026": {"I": 5310000, "II": 4730000, "III": 4140000, "IV": 3700000},
                  "2027": {"I": 5700000, "II": 5080000, "III": 4450000, "IV": 4040000}},
           "si_cap": 50600000, "ot_m": 40, "ot_y": 200, "ot_y_sp": 300}


def payroll_page():
    L = lambda ja, vi: ja if LANG == "ja" else vi
    data = json.dumps({"p": PAYROLL, "lang": LANG}, ensure_ascii=False)
    cols = [("名前", "Tên"), ("月給（最低賃金と比べる賃金）", "Lương tháng (để so với lương tối thiểu)"), ("社会保険の算定給与", "Tiền lương đóng BHXH"),
            ("今月の残業時間", "Giờ làm thêm tháng này"), ("今年の残業時間（累計）", "Giờ làm thêm năm nay (lũy kế)"), ("地域（I〜IV・任意）", "Vùng (I–IV, không bắt buộc)")]
    colh = "".join(f'<li><b>{i + 1}</b>{t(a, b)}</li>' for i, (a, b) in enumerate(cols))
    body = f"""<div class="page-head"><div class="wrap"><div class="kicker">PAYROLL CHECK</div>
{t("給与チェック", "Kiểm tra lương", "h1")}
{t("最低賃金・社会保険と失業保険の算定上限・残業時間の上限を確かめます。1人分なら手で入力、全員分ならExcelから貼り付けるだけ。問題のある人だけを一覧にできます。手取りや残業代などの金額を出すときは「手取り・残業代・退職手当の計算」を使ってください。", "Kiểm tra lương tối thiểu, mức trần đóng BHXH, BHTN và giới hạn làm thêm. 1 người thì nhập tay, cả công ty thì dán từ Excel. Có thể chỉ hiện người có vấn đề. Để tính số tiền thực nhận, làm thêm… hãy dùng “Tính thực nhận, làm thêm, trợ cấp thôi việc”.", "p", ' class="sub"')}
</div></div>
<section class="pad"><div class="wrap">
<div class="pr-grid">
<div class="pr-in"><div class="pr-l">
<div class="pr-row"><label class="ob-l">{t("いつの最低賃金で比べますか", "So với lương tối thiểu nào")}<select id="prYear"><option value="2027">{t("2027年1月1日から", "Từ 01/01/2027")}</option><option value="2026">{t("2026年（いま）", "Năm 2026 (hiện hành)")}</option></select></label>
<label class="ob-l">{t("勤務地の地域（列6が空のとき）", "Vùng (khi cột 6 trống)")}<select id="prReg"><option value="I">{t("第1地域", "Vùng I")}</option><option value="II">{t("第2地域", "Vùng II")}</option><option value="III">{t("第3地域", "Vùng III")}</option><option value="IV">{t("第4地域", "Vùng IV")}</option></select></label></div>
{reg_help("../../")}
<label class="hc-cb" style="margin-top:8px"><input type="checkbox" id="prSp"><span>{t("特例業種（繊維・電子など。年300時間まで）", "Ngành đặc thù (dệt may, điện tử… tối đa 300 giờ/năm)")}</span></label>
<div class="pr-cols"><b>{t("貼り付ける列の順番（1行に1人）", "Thứ tự cột khi dán (mỗi dòng 1 người)")}</b><ol>{colh}</ol>
<p class="hc-hint">{t("3〜6列目は空でもかまいません（空の列は確かめません）。社会保険の算定給与が空なら、月給と同じとして見ます。", "Cột 3–6 có thể để trống (cột trống không kiểm tra). Nếu trống tiền lương đóng BHXH thì coi bằng lương tháng.")}</p></div>
</div><div class="pr-r"><div class="pr-quick"><b>{t("1人分を入れる", "Nhập 1 người")}</b><div class="pr-qr"><input id="prQn" placeholder="{E(L("名前（任意）", "Tên (không bắt buộc)"))}"><input id="prQw" inputmode="numeric" placeholder="{E(L("月給", "Lương tháng"))}"><input id="prQs" inputmode="numeric" placeholder="{E(L("社会保険の算定給与", "Lương đóng BHXH"))}"><input id="prQm" inputmode="decimal" placeholder="{E(L("今月の残業時間", "Giờ làm thêm tháng"))}"><input id="prQy" inputmode="decimal" placeholder="{E(L("今年の残業時間", "Giờ làm thêm năm"))}"></div><button type="button" class="btn btn-line" id="prQadd">{t("追加して確かめる", "Thêm và kiểm tra")}</button></div>
<b class="pr-or">{t("全員分は、下にExcelから貼り付け", "Cả công ty: dán từ Excel vào ô dưới")}</b>
<textarea id="prIn" rows="10" placeholder="Nguyen Van A	5500000	5500000	12	150&#10;Tran Thi B	52000000	52000000	42	210"></textarea>
<div class="mw-btns"><button type="button" class="btn btn-main" id="prRun">{t("チェックする", "Kiểm tra")}</button><button type="button" class="btn btn-line" id="prSample">{t("見本を入れる", "Điền dữ liệu mẫu")}</button><button type="button" class="btn btn-line" id="prTpl">{t("入力用のCSVをダウンロード", "Tải CSV mẫu để nhập")}</button></div>
<p class="hc-hint">{ic("lock", 14, "#4A5656")} {t("入力した内容はこのブラウザの中だけで計算し、どこにも送らず、保存もしません。", "Dữ liệu chỉ được tính trong trình duyệt này, không gửi đi và không lưu lại.")}</p>
</div>
</div>
<div class="pr-out">
<div class="pr-rules" id="prRules"></div>
<div id="prSum" class="pr-sum">{t("左に一覧を貼り付けて「チェックする」を押してください。", "Dán danh sách bên trái rồi bấm “Kiểm tra”.")}</div>
<div id="prRes" hidden>
<div class="pr-tools"><label class="hc-cb"><input type="checkbox" id="prOnly" checked><span>{t("問題のある人だけ表示", "Chỉ hiện người có vấn đề")}</span></label><button type="button" class="btn btn-line" id="prCsv">{t("結果をCSVで保存", "Lưu kết quả (CSV)")}</button></div>
<div style="overflow-x:auto"><table class="pr-table"><thead><tr><th>#</th><th>{t("名前", "Tên")}</th><th>{t("最低賃金", "Lương tối thiểu")}</th><th>{t("社会保険の上限", "Trần BHXH")}</th><th>{t("失業保険の上限", "Trần BHTN")}</th><th>{t("今月の残業", "Làm thêm tháng")}</th><th>{t("今年の残業", "Làm thêm năm")}</th></tr></thead><tbody id="prRows"></tbody></table></div>
</div>
</div>
</div>
<div class="hc-note">{t("根拠：最低賃金 政令293/2025（2026年）・政令399/2026（2027年1月1日から）／社会保険・健康保険の算定上限 月50.6百万ドン（基礎給与の20倍、2026年7月分から。社会保険法2024 第31条・政令161/2026）／失業保険の算定上限 地域別最低賃金の20倍（雇用法2025）／残業の上限 月40時間・年200時間、特例業種は年300時間（労働法典2019 第107条・政令145/2020）。", "Căn cứ: lương tối thiểu NĐ 293/2025 (2026), NĐ 399/2026 (từ 01/01/2027) / trần đóng BHXH, BHYT 50,6 triệu đồng/tháng (20 lần lương cơ sở, từ tháng 7/2026; Luật BHXH 2024 Điều 31, NĐ 161/2026) / trần đóng BHTN 20 lần lương tối thiểu vùng (Luật Việc làm 2025) / giới hạn làm thêm 40 giờ/tháng, 200 giờ/năm, ngành đặc thù 300 giờ/năm (BLLĐ 2019 Điều 107, NĐ 145/2020).")}<br>
{t("最低賃金は、通常の労働時間を働いた場合の職務・役職に応じた賃金で比べます。どの手当を含めてよいかは扱いが分かれるため、迷う場合は専門家に確認してください。1日12時間の上限は、日ごとの勤怠で確かめてください。掲載内容は一般的な情報で、法的助言ではありません。最終的な判断と責任はご利用の会社にあります。", "So sánh lương tối thiểu với tiền lương theo công việc, chức danh cho thời giờ làm việc bình thường. Việc tính phụ cấp nào có nhiều cách hiểu, nếu phân vân hãy hỏi chuyên gia. Giới hạn 12 giờ/ngày hãy kiểm tra theo chấm công từng ngày. Nội dung là thông tin chung, không phải tư vấn pháp lý. Quyết định và trách nhiệm cuối cùng thuộc về doanh nghiệp sử dụng.")} {t("最終更新 " + UPDATED, "Cập nhật " + UPDATED)}</div>
</div></section>
<script>
(function(){{
var D={data},P=D.p,J=D.lang==='ja',last=[];
function T(a,b){{return J?a:b}}
function fmt(n){{return Math.round(n).toString().replace(/\\B(?=(\\d{{3}})+(?!\\d))/g,J?',':'.')}}
function esc(s){{var d=document.createElement('div');d.textContent=s==null?'':s;return d.innerHTML}}
function money(v){{v=(v||'').replace(/[^0-9]/g,'');return v?+v:null}}
function hours(v){{v=(v||'').trim().replace(',','.').replace(/[^0-9.]/g,'');return v?parseFloat(v):null}}
function sel(){{return {{y:document.getElementById('prYear').value,r:document.getElementById('prReg').value,sp:document.getElementById('prSp').checked}}}}
function rules(){{var s=sel(),mw=P.mw[s.y][s.r];
  document.getElementById('prRules').innerHTML='<span>'+T('最低賃金（第'+({{I:1,II:2,III:3,IV:4}})[s.r]+'地域・'+s.y+'年）','Lương tối thiểu (vùng '+s.r+', '+s.y+')')+'<b>'+fmt(mw)+'</b></span><span>'+T('社会保険の算定上限','Trần đóng BHXH')+'<b>'+fmt(P.si_cap)+'</b></span><span>'+T('失業保険の算定上限','Trần đóng BHTN')+'<b>'+fmt(mw*20)+'</b></span><span>'+T('残業の上限','Giới hạn làm thêm')+'<b>'+T('月'+P.ot_m+'時間・年'+(s.sp?P.ot_y_sp:P.ot_y)+'時間',P.ot_m+' giờ/tháng · '+(s.sp?P.ot_y_sp:P.ot_y)+' giờ/năm')+'</b></span>';}}
function parse(){{var out=[];document.getElementById('prIn').value.split(/\\r?\\n/).forEach(function(line){{
  if(!line.trim())return;var c=line.split(/\\t|;|,(?=\\s*[^0-9])/);if(c.length<2)c=line.split(',');
  var w=money(c[1]);if(w===null)return;
  var r=(c[5]||'').trim().toUpperCase();if(!/^(I|II|III|IV)$/.test(r))r='';
  out.push({{name:(c[0]||'').trim(),w:w,si:money(c[2]),om:hours(c[3]),oy:hours(c[4]),r:r}});
}});return out}}
function check(x){{var s=sel(),reg=x.r||s.r,mw=P.mw[s.y][reg],res={{}},si=x.si===null?x.w:x.si,ycap=s.sp?P.ot_y_sp:P.ot_y;
  res.mw=x.w>=mw?['ok',T('OK','Đạt')]:['ng',T('不足 ','Thiếu ')+fmt(mw-x.w)];
  res.si=si>P.si_cap?['warn',T('上限超え：'+fmt(P.si_cap)+'で計算','Vượt trần: tính theo '+fmt(P.si_cap))]:['ok',T('上限内','Trong mức trần')];
  res.ui=si>mw*20?['warn',T('上限超え：'+fmt(mw*20)+'で計算','Vượt trần: tính theo '+fmt(mw*20))]:['ok',T('上限内','Trong mức trần')];
  res.om=x.om===null?['na','—']:x.om>P.ot_m?['ng',x.om+T('時間（上限超え）',' giờ (vượt)')]:['ok',x.om+T('時間',' giờ')];
  res.oy=x.oy===null?['na','—']:x.oy>ycap?['ng',x.oy+T('時間（上限超え）',' giờ (vượt)')]:(x.oy>P.ot_y?['warn',x.oy+T('時間（200時間超の届出）',' giờ (thông báo >200 giờ)')]:['ok',x.oy+T('時間',' giờ')]);
  res.bad=['mw','si','ui','om','oy'].some(function(k){{return res[k][0]==='ng'||res[k][0]==='warn'}});res.reg=reg;return res}}
function draw(){{rules();if(!last.length)return;
  var rows=last.map(function(x,i){{return {{i:i+1,x:x,c:check(x)}}}}),only=document.getElementById('prOnly').checked;
  var cnt=function(k,t){{return rows.filter(function(r){{return r.c[k][0]===t}}).length}};
  var bad=rows.filter(function(r){{return r.c.bad}}).length;
  document.getElementById('prSum').className='pr-sum '+(bad?'ng':'ok');
  document.getElementById('prSum').innerHTML=(bad?'<big>'+bad+'</big> / '+rows.length+T(' 人に確かめることがあります',' người cần kiểm tra'):'<big>'+rows.length+'</big>'+T(' 人全員、問題は見つかりませんでした',' người đều không có vấn đề'))+
    '<div class="pr-k"><span class="'+(cnt('mw','ng')?'ng':'')+'">'+T('最低賃金を下回る','Thấp hơn tối thiểu')+' <b>'+cnt('mw','ng')+'</b></span><span>'+T('社会保険の上限超え','Vượt trần BHXH')+' <b>'+cnt('si','warn')+'</b></span><span>'+T('失業保険の上限超え','Vượt trần BHTN')+' <b>'+cnt('ui','warn')+'</b></span><span class="'+(cnt('om','ng')?'ng':'')+'">'+T('月の残業の上限超え','Vượt giới hạn làm thêm tháng')+' <b>'+cnt('om','ng')+'</b></span><span class="'+(cnt('oy','ng')?'ng':'')+'">'+T('年の残業の上限超え','Vượt giới hạn làm thêm năm')+' <b>'+cnt('oy','ng')+'</b></span><span>'+T('200時間超の届出','Thông báo >200 giờ')+' <b>'+cnt('oy','warn')+'</b></span></div>';
  document.getElementById('prRows').innerHTML=rows.filter(function(r){{return !only||r.c.bad}}).map(function(r){{var c=r.c;function td(k){{return '<td><span class="pr-b b-'+c[k][0]+'">'+esc(c[k][1])+'</span></td>'}}
    return '<tr class="'+(c.bad?'bad':'')+'"><td>'+r.i+'</td><td>'+esc(r.x.name)+'<small>'+fmt(r.x.w)+(r.x.r?' · '+r.x.r:'')+'</small></td>'+td('mw')+td('si')+td('ui')+td('om')+td('oy')+'</tr>'}}).join('')||'<tr><td colspan="7">'+T('問題のある人はいません','Không có người có vấn đề')+'</td></tr>';
  document.getElementById('prRes').hidden=false;
}}
document.getElementById('prRun').addEventListener('click',function(){{last=parse();if(!last.length){{document.getElementById('prSum').className='pr-sum ng';document.getElementById('prSum').textContent=T('読み取れる行がありませんでした。2列目に月給の数字があるか確かめてください。','Không đọc được dòng nào. Hãy kiểm tra cột 2 có số lương tháng.');document.getElementById('prRes').hidden=true;return}}draw()}});
document.getElementById('prSample').addEventListener('click',function(){{document.getElementById('prIn').value=['Nguyen Van A\\t5800000\\t5800000\\t12\\t96','Tran Thi B\t5500000\\t5500000\\t38\\t180','Le Van C\t62000000\\t62000000\\t8\\t60','Pham Thi D\t9500000\\t9500000\\t44\\t205','Hoang Van E\t4300000\\t4300000\\t20\\t150\\tIII'].join('\\n');last=parse();draw()}});
document.getElementById('prQadd').addEventListener('click',function(){{var g=function(i){{return document.getElementById(i).value.trim()}};if(!g('prQw')){{document.getElementById('prQw').focus();return}}var ta=document.getElementById('prIn');var line=[g('prQn')||(J?'（名前なし）':'(không tên)'),g('prQw'),g('prQs'),g('prQm'),g('prQy')].join('\\t');ta.value=(ta.value.trim()?ta.value.replace(/\\s+$/,'')+'\\n':'')+line;['prQn','prQw','prQs','prQm','prQy'].forEach(function(i){{document.getElementById(i).value=''}});last=parse();draw()}});
['prYear','prReg','prSp','prOnly'].forEach(function(id){{document.getElementById(id).addEventListener('change',draw)}});
function dl(name,txt){{var b=new Blob(['\ufeff'+txt],{{type:'text/csv'}}),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();a.remove()}}
document.getElementById('prTpl').addEventListener('click',function(){{dl('payroll-check-template.csv',[T('名前,月給,社会保険の算定給与,今月の残業時間,今年の残業時間,地域','Tên,Lương tháng,Tiền lương đóng BHXH,Giờ làm thêm tháng,Giờ làm thêm năm,Vùng'),'Nguyen Van A,5800000,5800000,12,96,I'].join('\\n'))}});
document.getElementById('prCsv').addEventListener('click',function(){{var L=['#,name,wage,region,minimum_wage,si_cap,ui_cap,overtime_month,overtime_year'];
  last.forEach(function(x,i){{var c=check(x);L.push([i+1,'"'+x.name.replace(/"/g,'""')+'"',x.w,c.reg,'"'+c.mw[1]+'"','"'+c.si[1]+'"','"'+c.ui[1]+'"','"'+c.om[1]+'"','"'+c.oy[1]+'"'].join(','))}});
  dl('payroll-check-result.csv',L.join('\\n'))}});
rules();
}})();
</script>"""
    return page("給与チェック（最低賃金・保険の上限・残業）", "Kiểm tra lương (tối thiểu, trần bảo hiểm, làm thêm)", body, "tools/payroll/index.html",
                "社員の給与の一覧を貼り付けて、ベトナムの最低賃金・社会保険と失業保険の算定上限・残業時間の上限を全員分まとめて確かめるツール。",
                "Dán danh sách lương để kiểm tra cùng lúc lương tối thiểu, mức trần đóng BHXH, BHTN và giới hạn giờ làm thêm tại Việt Nam.")


# ---------- 就業規則・労働契約の改正点チェックリスト（2026-12-30） ----------
RULES = json.loads((ROOT / "content" / "tools" / "rules.json").read_text(encoding="utf-8"))


def rules_page():
    data = json.dumps({"r": RULES, "lang": LANG}, ensure_ascii=False)
    conds = [("size10", "従業員10人以上", "Từ 10 người lao động"), ("prob", "試用期間を置く", "Có thử việc"), ("ot", "残業がある", "Có làm thêm giờ"),
             ("ot_over", "年200時間を超える残業がある", "Có làm thêm trên 200 giờ/năm"), ("econ", "電子の労働契約を使う", "Dùng hợp đồng điện tử"),
             ("not_sme", "中小企業ではない", "Không phải DN nhỏ và vừa"), ("site", "工場・建設・倉庫など現場の作業がある", "Có công việc tại hiện trường")]
    condh = "".join(f'<label class="ob-cb"><input type="checkbox" data-c="{k}"><span>{t(a, b)}</span></label>' for k, a, b in conds)
    docf = "".join(f'<button type="button" class="hc-ty" data-d="{k}" aria-pressed="true">{t(a, b)}</button>' for k, (a, b) in RULES["docs"].items())
    body = f"""<div class="page-head"><div class="wrap"><div class="kicker">RULES &amp; CONTRACT REVIEW</div>
{t("就業規則・労働契約の改正点チェックリスト", "Danh sách rà soát nội quy và hợp đồng lao động theo luật mới", "h1")}
{t("新しい法令に合わせて、就業規則・労働契約・賃金表のどこを直すかを、施行日の近い順に確かめられます。祝日が年13日になる2027年3月1日の前に見直しましょう。", "Kiểm tra theo thứ tự ngày hiệu lực những chỗ cần sửa trong nội quy, hợp đồng, thang lương theo luật mới. Hãy rà soát trước ngày 01/3/2027 khi ngày nghỉ lễ tăng lên 13 ngày/năm.", "p", ' class="sub"')}
</div></div>
<section class="pad"><div class="wrap ob">
<div class="ob-grid">
<aside class="ob-side">
<div class="ob-box"><b>{t("自社の条件", "Điều kiện của DN")}</b>{condh}<p class="hc-hint" id="rlFrom"></p></div>
<div class="ob-box"><b>{t("直す書類で絞り込む", "Lọc theo văn bản cần sửa")}</b><div class="hc-tys">{docf}</div>
<label class="ob-cb"><input type="checkbox" id="rlHide"><span>{t("済み・当てはまらないを隠す", "Ẩn mục đã xong, không áp dụng")}</span></label></div>
<div class="ob-box"><div class="ob-prog"><span id="rlPct"></span><i><b id="rlBar"></b></i></div>
<div class="ob-acts"><button type="button" class="btn btn-line" id="rlCopy">{t("一覧をコピー", "Sao chép danh sách")}</button><button type="button" class="btn btn-line" id="rlPrint">{t("印刷する", "In")}</button><button type="button" class="ob-reset" id="rlReset">{t("記録を消す", "Xóa ghi chú")}</button></div>
<p class="hc-hint">{ic("lock", 14, "#4A5656")} {t("記録はこのブラウザの中だけに保存します。", "Ghi chú chỉ lưu trong trình duyệt này.")}</p></div>
</aside>
<div class="ob-main" id="rlList"></div>
</div>
<div class="hc-note">{t("根拠：承認済みの新法令速報と実務の解説、法令データベース「義務・期限一覧」の確定分（各項目に記載）。規則・契約の文面そのものは、会社ごとに専門家の確認を受けてください。", "Căn cứ: tin văn bản mới và bài hướng dẫn đã duyệt, phần đã xác nhận của “Danh sách nghĩa vụ, thời hạn” (ghi ở từng mục). Nội dung cụ thể của nội quy, hợp đồng nên được chuyên gia kiểm tra cho từng DN.")}<br>
{t("掲載内容は一般的な情報で、法的助言ではありません。最終的な判断と責任はご利用の会社にあります。", "Nội dung là thông tin chung, không phải tư vấn pháp lý. Quyết định và trách nhiệm cuối cùng thuộc về doanh nghiệp sử dụng.")} {t("最終更新 " + UPDATED, "Cập nhật " + UPDATED)}</div>
</div></section>
<script>
(function(){{
var D={data},R=D.r,J=D.lang==='ja',K='spacea_rules',up='../../';
function T(a,b){{return J?a:b}}
var S={{c:{{size10:true,prob:true,ot:true}},st:{{}},df:{{rule:1,contract:1,pay:1,proc:1}},hide:false}};
try{{var o=JSON.parse(localStorage.getItem(K)||'null');if(o)S=Object.assign(S,o)}}catch(e){{}}
var A=null;try{{var im=JSON.parse(localStorage.getItem('spacea_impact')||'null');A=(im&&im.a&&Object.keys(im.a).length)?im.a:JSON.parse(sessionStorage.getItem('spacea_check')||'null')}}catch(e){{}}
if(A&&!S.cInit){{S.c={{size10:A.size&&A.size!=='s1',prob:A.hire!=='n',ot:A.ot==='y'||A.ot==='over',ot_over:A.ot==='over',econ:false,not_sme:A.sme==='n',site:A.site==='y'}};S.cInit=1}}
document.getElementById('rlFrom').textContent=A?T('自社チェックの答えから入れました。','Đã điền từ câu trả lời tự kiểm tra.'):T('自社チェックに答えると自動で入ります。','Sẽ tự điền nếu trả lời tự kiểm tra.');
function save(){{try{{localStorage.setItem(K,JSON.stringify(S))}}catch(e){{}}}}
function esc(s){{var d=document.createElement('div');d.textContent=s==null?'':s;return d.innerHTML}}
var today=new Date();today.setHours(0,0,0,0);
function effLab(e){{if(!e)return '';var p=e.split('-'),d=new Date(+p[0],p[1]-1,+p[2]);var md=J?(+p[0])+'年'+(+p[1])+'月'+(+p[2])+'日':p[2]+'/'+p[1]+'/'+p[0];
  return d>today?'<span class="rl-eff soon">'+T(md+'から',' Từ '+md)+'</span>':'<span class="rl-eff now">'+T('施行済み（'+md+'）','Đã có hiệu lực ('+md+')')+'</span>'}}
function vis(it){{return !it.cond||S.c[it.cond]}}
function draw(){{
  document.querySelectorAll('[data-c]').forEach(function(e){{e.checked=!!S.c[e.dataset.c]}});
  document.querySelectorAll('[data-d]').forEach(function(b){{b.setAttribute('aria-pressed',S.df[b.dataset.d]?'true':'false')}});
  document.getElementById('rlHide').checked=!!S.hide;
  var tot=0,done=0,html='',n=0;
  R.groups.forEach(function(g){{var its=g.items.filter(function(it){{return vis(it)&&it.docs.some(function(d){{return S.df[d]}})}});
    var rows='';its.forEach(function(it){{var st=S.st[it.id]||'';tot++;if(st)done++;if(S.hide&&st)return;
      var dt=it.d&&it.d[0]?T(it.d[0],it.d[1]):'',links='';if(it.tool)links+='<a class="ob-tool" href="'+up+it.tool[0]+'">'+esc(T(it.tool[1],it.tool[2]))+' →</a>';if(it.l)links+='<a class="ob-lk" href="'+up+it.l[0]+'">'+esc(T(it.l[1],it.l[2]))+' →</a>';
      var chips=it.docs.map(function(d){{return '<span class="rl-doc">'+esc(T(R.docs[d][0],R.docs[d][1]))+'</span>'}}).join('');
      rows+='<div class="rl-it'+(st?' st-'+st:'')+'"><div class="ob-x"><div class="rl-tg">'+chips+effLab(it.eff)+'</div><b>'+esc(T(it.ja,it.vi))+'</b>'+(dt?'<span class="ob-d">'+esc(dt)+'</span>':'')+'<span class="ob-f"><small>'+T('根拠：','Căn cứ: ')+esc(it.b)+'</small>'+links+'</span></div>'+
        '<div class="rl-st" role="group"><button type="button" data-s="done" data-k="'+it.id+'" aria-pressed="'+(st==='done')+'">'+T('直した','Đã sửa')+'</button><button type="button" data-s="ok" data-k="'+it.id+'" aria-pressed="'+(st==='ok')+'">'+T('直す必要なし','Không cần sửa')+'</button></div></div>'}});
    if(rows)html+='<div class="ob-stage"><h2><span>'+(++n)+'</span>'+esc(T(g.g[0],g.g[1]))+'</h2>'+rows+'</div>'}});
  document.getElementById('rlList').innerHTML=html||'<p class="hc-hint">'+T('表示する項目がありません。','Không có mục nào.')+'</p>';
  var pct=tot?Math.round(done*100/tot):0;document.getElementById('rlPct').textContent=T('確認済み ','Đã rà soát ')+done+' / '+tot+'（'+pct+'%）';document.getElementById('rlBar').style.width=pct+'%';
}}
document.addEventListener('click',function(e){{var b=e.target.closest('[data-s]');if(b){{var k=b.dataset.k;S.st[k]=S.st[k]===b.dataset.s?'':b.dataset.s;save();draw();return}}
  var d=e.target.closest('[data-d]');if(d){{S.df[d.dataset.d]=S.df[d.dataset.d]?0:1;save();draw()}}}});
document.addEventListener('change',function(e){{var t=e.target;if(t.dataset.c){{S.c[t.dataset.c]=t.checked;S.cInit=1}}else if(t.id==='rlHide')S.hide=t.checked;else return;save();draw()}});
document.getElementById('rlReset').addEventListener('click',function(){{S.st={{}};save();draw()}});
document.getElementById('rlPrint').addEventListener('click',function(){{window.print()}});
document.getElementById('rlCopy').addEventListener('click',function(){{
  var L=[T('【就業規則・労働契約の改正点チェックリスト】','[Danh sách rà soát nội quy, hợp đồng lao động]')];
  R.groups.forEach(function(g){{var its=g.items.filter(vis);if(!its.length)return;L.push('','■ '+T(g.g[0],g.g[1]));its.forEach(function(it){{var st=S.st[it.id];L.push((st==='done'?'☑ ':st==='ok'?'－ ':'☐ ')+T(it.ja,it.vi)+'（'+it.docs.map(function(d){{return T(R.docs[d][0],R.docs[d][1])}}).join('・')+'）')}})}});
  L.push('',T('※一般的な情報で、法的助言ではありません。最終的な判断と責任は会社にあります。','* Thông tin chung, không phải tư vấn pháp lý. Quyết định và trách nhiệm cuối cùng thuộc về DN.'));
  var txt=L.join('\\n'),b=document.getElementById('rlCopy');
  (navigator.clipboard?navigator.clipboard.writeText(txt):Promise.reject()).then(function(){{b.textContent=T('コピーしました','Đã sao chép')}},function(){{var ta=document.createElement('textarea');ta.value=txt;document.body.appendChild(ta);ta.select();document.execCommand('copy');ta.remove();b.textContent=T('コピーしました','Đã sao chép')}});
  setTimeout(function(){{b.textContent=T('一覧をコピー','Sao chép danh sách')}},1800)}});
draw();
}})();
</script>"""
    return page("就業規則・労働契約の改正点チェックリスト", "Danh sách rà soát nội quy và hợp đồng lao động", body, "tools/rules/index.html",
                "新しい法令に合わせて、就業規則・労働契約・賃金表のどこを直すかを確かめるチェックリスト（祝日13日・最低賃金・個人データ・労働安全衛生など）。",
                "Danh sách rà soát những chỗ cần sửa trong nội quy, hợp đồng, thang lương theo luật mới (13 ngày lễ, lương tối thiểu, dữ liệu cá nhân, ATVSLĐ…).")


def main():
    global LANG
    items = load_articles()
    topics = load_topics()
    global UPDATES, ARTICLES
    UPDATES = load_updates()
    ARTICLES = items
    global GLOSSARY
    GLOSSARY = load_glossary()
    pages = {"index.html": lambda: index_page(items, topics),
             "topics/index.html": lambda: topics_index_page(topics),
             "articles/index.html": lambda: list_page(items, topics),
             "legal/index.html": legal_page,
             "tools/check/index.html": check_page,
             "tools/check/result.html": lambda: check_result_page(topics),
             "tools/impact/index.html": lambda: impact_page(UPDATES),
             "updates/index.html": lambda: updates_index_page(UPDATES),
             "start/index.html": start_page,
             "tools/index.html": tools_index_page,
             "tools/calendar/index.html": lambda: calendar_page(UPDATES),
             "tools/onboard/index.html": onboard_page,
             "tools/payroll/index.html": payroll_page,
             "tools/rules/index.html": rules_page}
    for d in UPDATES:
        pages[f'updates/{d["id"]}.html'] = (lambda d=d: update_page(d, topics))
    for d in items:
        pages[f'articles/{d["id"]}.html'] = (lambda d=d: article_page(d))
    for d in topics.values():
        pages[f'topics/{d["id"]}.html'] = (lambda d=d: topic_page(d, items, topics))
    # 前回の日本語版を消してから作り直す（消した記事が残らないように）
    if (SITE / "ja").exists():
        shutil.rmtree(SITE / "ja")
    for sub in ("articles", "topics", "updates", "glossary"):
        for f in (SITE / sub).glob("*.html"):
            f.unlink()
    for LANG in LANGS:
        root = SITE / "ja" if LANG == "ja" else SITE
        built = {path: gl_link(make(), path) for path, make in pages.items()}
        if GLOSSARY:  # 用語のページは、ほかのページで「どこに出てくるか」を集めてから作る
            built["glossary/index.html"] = glossary_index_page(GLOSSARY)
            for d in GLOSSARY:
                p = f'glossary/{d["id"]}.html'
                built[p] = gl_link(glossary_page(d, topics), p, exclude=d["id"])
        if GLOSSARY:  # 用語集の一覧のサムネイル（図解をSVGファイルに書き出す）
            gdir = SITE / "assets" / "glossary"
            gdir.mkdir(parents=True, exist_ok=True)
            for d in GLOSSARY:
                if d.get("figure"):
                    svg = glossary_fig.render(d["figure"], LANG).replace('class="gl-fig desk" ', '', 1)
                    svg = svg.replace('<svg ', '<svg style="background:#fff" ', 1) if 'style="' not in svg[:200] else svg
                    (gdir / f'{d["id"]}-{LANG}.svg').write_text(svg, encoding="utf-8")
        for path, html_text in built.items():
            dest = root / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(html_text, encoding="utf-8")
    # 1法令1ページに統合した旧URL（図解記事）を、速報のページへ転送する（2026-12-25）
    lines = []
    for old, new in MOVED.items():
        for LANG in LANGS:
            root = SITE / "ja" if LANG == "ja" else SITE
            pre = "/ja/" if LANG == "ja" else "/"
            (root / old).parent.mkdir(parents=True, exist_ok=True)
            (root / old).write_text(f'<!DOCTYPE html><html lang="{LANG}"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
                                    f'<link rel="canonical" href="{abs_url(LANG, new)}"><meta http-equiv="refresh" content="0; url={abs_url(LANG, new)}">'
                                    f'<title>HR Hands</title></head><body><a href="{abs_url(LANG, new)}">{abs_url(LANG, new)}</a></body></html>', encoding="utf-8")
            lines.append(f"{pre}{old} {pre}{new} 301")
    (SITE / "_redirects").write_text("\n".join(lines) + "\n", encoding="utf-8")
    LANG = LANGS[0]
    for name in HAND_TOOLS:
        hand_tool(name)
    (SITE / "data").mkdir(exist_ok=True)
    summary = [{k: d.get(k) for k in ("id", "title_ja", "title_vi", "lead_ja", "lead_vi", "deadline", "approved")} for d in items]
    (SITE / "data" / "articles.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    gl_paths = (["glossary/index.html"] + [f'glossary/{d["id"]}.html' for d in GLOSSARY]) if GLOSSARY else []
    all_paths = list(pages) + gl_paths + [f"tools/{n}/index.html" for n in HAND_TOOLS]
    (SITE / "sitemap.xml").write_text(sitemap(all_paths), encoding="utf-8")
    print(f"{len(items)}本の記事で、ベトナム語（/）と日本語（/ja/）のページを作りました"
          f"（{len(all_paths)}ページ×2言語、下書きを含む: {INCLUDE_DRAFTS}）")


if __name__ == "__main__":
    main()
