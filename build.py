#!/usr/bin/env python3
"""HRサイト（SPACE A HR LAW BRIEF）の静的ページを作るスクリプト。

デザインは、全体図のサイトデザインVer0.3（日本語・ベトナム語）と同じトーン。
content/articles/*.json（承認済みの記事）から、次のファイルを site/ に書き出す。
- site/index.html          トップページ
- site/articles/index.html 記事一覧
- site/articles/<ID>.html  記事ページ（日越）
- site/legal/index.html    ご利用について（免責）
- site/data/articles.json  記事の一覧データ

使い方：python3 build.py
- 承認済み（"approved": true）の記事だけを公開する。
- --include-drafts を付けると、未承認の記事も「確認中」として出す（関係者の確認用。コミットしない）。
外部ライブラリは使わない（Pythonの標準機能だけで動く）。
"""
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).parent
SITE = ROOT / "site"
CONTENT = ROOT / "content" / "articles"
INCLUDE_DRAFTS = "--include-drafts" in sys.argv
UPDATED = "2026-12-21"  # トップの「最終更新」。記事を公開したら更新する
E = html.escape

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
    """日越の両方を持つ要素。表示は assets/lang.js が切り替える。"""
    return f'<{tag}{attrs} data-ja="{E(ja)}" data-vi="{E(vi)}">{E(ja)}</{tag}>'


def badge(ja, vi, kind="ok", icon=""):
    return f'<span class="badge b-{kind}">{icon}{t(ja, vi)}</span>'


# ---------- ページの外枠（ヘッダー・フッター） ----------
def page(title_ja, body, depth=0, desc=""):
    up = "../" * depth
    trust = [("政府の公式発表をもとに作成", "Dựa trên văn bản chính thức của Chính phủ"),
             (f"最終更新 {UPDATED}", f"Cập nhật {UPDATED}"),
             ("入力した内容はブラウザの中だけで処理", "Dữ liệu nhập chỉ xử lý trong trình duyệt")]
    titems = "".join(f'<span>{ic("check", 15, "#9FD3D3", 2.4)}{t(a, b)}</span>' for a, b in trust)
    nav = [("index.html#new", "最新の法令", "Pháp luật mới"),
           ("tools/reports/index.html", "HRカレンダー", "Lịch HR"),
           ("index.html#tools", "ツール・書式", "Công cụ · Biểu mẫu"),
           ("index.html#learn", "学ぶ・つながる", "Học · Kết nối"),
           ("legal/index.html", "ご利用について", "Điều khoản")]
    navh = "".join(f'<a href="{up}{h}">{t(a, b)}</a>' for h, a, b in nav)
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{E(title_ja)} | SPACE A HR LAW BRIEF</title>
<meta name="description" content="{E(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;900&family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/site.css">
<script src="{up}assets/lang.js"></script>
</head>
<body>
<div class="trust"><div class="wrap"><div class="items">{titems}</div>
<div class="lang" role="group" aria-label="言語 / Ngôn ngữ"><button type="button" data-l="vi" aria-pressed="false">Tiếng Việt</button><button type="button" data-l="ja" aria-pressed="true">日本語</button></div></div></div>
<header class="site-head"><div class="wrap">
<a class="logo" href="{up}index.html"><span class="mark">A</span><span class="words"><b>SPACE A</b><small>HR LAW BRIEF</small></span></a>
<nav aria-label="メインメニュー">{navh}</nav>
{t("試用版", "Bản dùng thử", "span", ' class="trial-pill"')}
</div></header>
<main>
{body}
</main>
<footer class="site-foot"><div class="wrap">
<div class="cols">
<div><div class="brand">SPACE A</div><div class="lines" style="margin-top:10px">SPACE A Co.,Ltd<br>132 Le Quang Dao, Ngu Hanh Son, Da Nang</div></div>
<div><b>{t("信頼への取り組み", "Cam kết tin cậy")}</b><div class="lines"><a href="{up}index.html#process">{t("解説ができるまで", "Quy trình làm bài")}</a><br><a href="{up}index.html#team">{t("つくっている人", "Đội ngũ")}</a><br><a href="{up}legal/index.html">{t("ご利用について", "Điều khoản sử dụng")}</a></div></div>
<div><b>{t("データの扱い", "Xử lý dữ liệu")}</b><div class="lines">{t("個人情報は集めていません", "Không thu thập thông tin cá nhân")}<br>{t("入力はブラウザの中だけで処理", "Dữ liệu nhập chỉ xử lý trong trình duyệt")}</div></div>
<div><b>{t("無料の道具", "Công cụ miễn phí")}</b><div class="lines"><a href="{up}tools/calc/index.html">{t("計算ツール", "Công cụ tính toán")}</a><br><a href="{up}tools/reports/index.html">{t("年次報告の提出準備", "Chuẩn bị báo cáo định kỳ")}</a><br><a href="{up}tools/docs/index.html">{t("書類のかんたん作成", "Lập văn bản nhanh")}</a></div></div>
</div>
<div class="legal">{t("掲載内容は公開されている法令にもとづく一般的な情報と、書類作成の補助です。法的助言ではありません。最終的な判断と提出の責任はご利用の会社にあります。重要な判断は社内の担当者や専門家にご確認ください。", "Nội dung là thông tin chung dựa trên văn bản pháp luật đã công bố và công cụ hỗ trợ soạn hồ sơ, không phải tư vấn pháp lý. Quyết định cuối cùng và trách nhiệm nộp hồ sơ thuộc về doanh nghiệp sử dụng. Vui lòng xác nhận với người phụ trách nội bộ hoặc chuyên gia trước khi quyết định.")}<br>{t("写真：Unsplash（TRAN NHU TUAN、BaljkanN4、Mimi Thian）。写真はイメージです。", "Ảnh: Unsplash (TRAN NHU TUAN, BaljkanN4, Mimi Thian). Ảnh minh họa.")}</div>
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
    if d.get("approved") and d.get("needs_lawyer"):
        out.append(badge("弁護士確認済み", "Luật sư đã kiểm tra", "ok", ic("scale", 12, "#1E6B4E", 2.2)))
    return "".join(out)


def thumb(d, up=""):
    name = THUMBS.get(d.get("thumb", ""), "penalty")
    return f'<img src="{up}assets/illust/{name}.svg" alt="">'


def article_card(d, up=""):
    dl = d.get("deadline", "")
    return (f'<a class="post-card" href="{up}articles/{E(d["id"])}.html"><div class="th">{thumb(d, up)}</div><div class="body">'
            f'<div style="display:flex;gap:6px;flex-wrap:wrap">{badges(d)}</div>'
            f'{t(d["title_ja"], d["title_vi"], "div", " class=\"t\"")}'
            f'{t(d["lead_ja"], d["lead_vi"], "div", " class=\"s\"")}'
            f'<div class="meta">{t("施行 " + dl, "Hiệu lực " + dl)}{t("出典 政府の公式発表", "Nguồn: văn bản chính thức")}</div>'
            f'</div></a>')


def empty_card(up=""):
    return (f'<div class="empty-card"><img src="{up}assets/illust/wage.svg" alt=""><div>'
            f'{t("最初の解説を準備しています", "Bài giải thích đầu tiên đang được chuẩn bị", "b")}'
            f'{t("AIの下書きを担当者と専門家が確認し、承認したものから掲載します。", "Bản nháp của AI được người phụ trách và chuyên gia kiểm tra; chỉ đăng các bài đã được duyệt.", "p")}'
            f'</div></div>')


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
    body = f"""<div class="page-head"><div class="wrap">
<div style="display:flex;gap:6px;flex-wrap:wrap">{badges(d)}</div>
{t(d["title_ja"], d["title_vi"], "h1")}
<p class="sub">{t(d["title_vi"], d["title_ja"])}</p>
</div></div>
<div class="wrap"><article class="post">
{t(d["lead_ja"], d["lead_vi"], "p", ' class="lead"')}
{table}
<h2>{t("会社がやること", "Doanh nghiệp cần làm")}</h2>
<ul class="todo">{todos}</ul>
<h2>{t("出典", "Nguồn")}</h2>
<ul>{srcs}</ul>
<p class="note">{t(d.get("disclaimer_ja", ""), d.get("disclaimer_vi", ""))}</p>
</article></div>"""
    return page(d["title_ja"], body, depth=1, desc=d["lead_ja"])


# ---------- トップページ ----------
def index_page(items):
    posts = "".join(article_card(d) for d in items[:4]) or empty_card()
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
        f'<a class="row" href="tools/reports/index.html"><span class="d"><b>{t(d, "Tỉnh" if d == "各省" else d)}</b>'
        f'{t(f"（{w}）", f"({wv})", "small") if w else ""}</span><span class="x">{t(a, b, "b")}{t(c, e, "small")}</span>{ic("arrow", 18, "#336666", 2.2)}</a>'
        for d, w, wv, a, b, c, e in deadlines)
    tools = [("calc", "tools/calc/index.html", "最低賃金チェック", "Kiểm tra lương tối thiểu", "地域別・月給／時給", "Theo vùng · lương tháng/giờ", "無料", "Miễn phí", "ok"),
             ("calc", "tools/calc/index.html", "手取り・残業代・退職手当", "Thực nhận · làm thêm · trợ cấp thôi việc", "社会保険・深夜労働も", "Kèm BHXH, làm đêm", "無料", "Miễn phí", "ok"),
             ("cal", "tools/reports/index.html", "年次報告の提出準備", "Chuẩn bị báo cáo định kỳ", "期限・提出先・写す数字", "Hạn, nơi nộp, số liệu cần nhập", "無料", "Miễn phí", "ok"),
             ("doc", "tools/docs/index.html", "書類のかんたん作成", "Lập văn bản nhanh", "日越・ベトナム書式・Word/PDF", "Song ngữ · thể thức VN · Word/PDF", "試用中", "Đang dùng thử", "deep")]
    toolh = "".join(f'<a class="tool" href="{h}"><span class="tp"><span class="ib">{ic(i, 20)}</span>{badge(bj, bv, k)}</span>{t(a, b, "b")}{t(c, d, "small")}</a>'
                    for i, h, a, b, c, d, bj, bv, k in tools)
    svcs = [("play", "動画研修", "Video đào tạo", "法令・給与・社会保険を10〜20分の動画で。見たあとにテストと修了証。", "Video 10–20 phút về pháp luật, lương, BHXH. Có bài kiểm tra và chứng nhận.", "#F7F1E8"),
            ("users", "少人数研修", "Đào tạo nhóm nhỏ", "Zoomで90分、最大4名。講師と対話しながら、自社のケースで練習します。", "90 phút qua Zoom, tối đa 4 người. Thực hành với tình huống của công ty.", "#EAF3F2"),
            ("live", "ライブ勉強会", "Hội thảo trực tuyến", "毎月テーマを決めて、変わる法令と実務を専門家・経験者と話し合います。", "Mỗi tháng một chủ đề, trao đổi với chuyên gia và người có kinh nghiệm.", "#F7F1E8"),
            ("chat", "HRコミュニティ", "Cộng đồng HR", "HR担当者どうしが聞き合える場所。運営スタッフも参加します。", "Nơi người làm HR hỏi đáp lẫn nhau, có nhân viên vận hành tham gia.", "#EAF3F2")]
    svch = "".join(f'<div class="svc" style="background:{bg}"><span class="tp"><span class="ib">{ic(i, 26)}</span>{badge("2027年〜", "Từ 2027", "warn")}</span>{t(a, b, "b")}{t(c, d, "p")}</div>'
                   for i, a, b, c, d, bg in svcs)
    team = [("team-editor.jpg", "編集担当", "Biên tập", "法令の解説と図解の編集", "Biên tập bài giải thích và hình minh họa"),
            ("team-support.jpg", "利用者サポート", "Hỗ trợ người dùng", "ツールの使い方や質問に回答", "Trả lời câu hỏi và cách dùng công cụ"),
            ("team-supervisor.jpg", "監修", "Thẩm định", "罰則・税・外国人雇用の解説を確認", "Kiểm tra bài về xử phạt, thuế, lao động nước ngoài")]
    teamh = "".join(f'<div class="member"><img src="assets/img/{f}" alt="" loading="lazy">{t(a, b, "div", " class=\"role\"")}{t(c, d, "p")}</div>'
                    for f, a, b, c, d in team)
    body = f"""
<section class="hero"><div class="wrap">
<div class="left">
{t("ベトナムで働く人事担当者のために", "Dành cho người làm nhân sự tại Việt Nam", "span", ' class="pill"')}
<h1>{t("ベトナムの労働法、", "Luật lao động Việt Nam,")}<br>{t("ひとりで抱えこまなくて", "bạn không cần")}<br>{t("大丈夫です。", "gánh một mình.")}</h1>
<p class="lead">{t("新しい法令を図解でかみくだいてお届けします。すべての解説に政府の出典と確認日を付けます。計算ツールや報告の準備も、無料で使えます。", "Chúng tôi giải thích luật mới bằng hình minh họa dễ hiểu. Mọi bài đều có nguồn chính thức và ngày kiểm tra. Công cụ tính toán và chuẩn bị báo cáo dùng miễn phí.")}</p>
<div class="quick">
<div class="q-title"><span class="ai">{ic("spark", 24, "#279F9F")}</span>{t("今日は、どれから始めますか？", "Hôm nay bạn muốn bắt đầu từ đâu?")}</div>
<div class="chips">
<a href="tools/calc/index.html">{t("最低賃金を下回っていない？", "Lương có thấp hơn mức tối thiểu?")}</a>
<a href="tools/calc/index.html">{t("残業代・退職手当を計算", "Tính làm thêm giờ, trợ cấp thôi việc")}</a>
<a href="tools/reports/index.html">{t("1月の行政報告の準備", "Chuẩn bị báo cáo tháng 1")}</a>
<a href="tools/docs/index.html">{t("同意書・通知書を作る", "Soạn văn bản đồng ý, thông báo")}</a>
</div></div>
</div>
<div class="right">
<div class="focus">
<div class="top">{badge("対応必須", "Bắt buộc thực hiện", "warn")}{t("今月の注目", "Nổi bật tháng này")}</div>
<h3>{t("年末〜1月の行政報告、", "Báo cáo hành chính cuối năm – tháng 1:")}<br>{t("期限が近づいています", "sắp đến hạn")}</h3>
<div class="src">{t("2026年分 ・ 自社に当てはまるかも確認", "Năm 2026 · kiểm tra công ty có thuộc diện không")}</div>
<ul>
<li><span class="d num">01/10</span>{t("労働安全衛生・労災・労働衛生", "ATVSLĐ · TNLĐ · y tế lao động")}</li>
<li><span class="d num">01/15</span>{t("失業保険の加入状況", "Tham gia bảo hiểm thất nghiệp")}</li>
<li><span class="d">{t("各省", "Tỉnh")}</span>{t("賃金・テト賞与", "Tiền lương, thưởng Tết")}</li>
</ul>
<div class="foot">{badge("根拠の法令を表示", "Ghi rõ căn cứ pháp lý", "ok", ic("check", 13, "#1E6B4E", 2.6))}{badge("確認日 2026.12.17", "Kiểm tra 17/12/2026", "mute")}<a class="badge b-deep" href="tools/reports/index.html" style="text-decoration:none">{t("提出準備へ →", "Chuẩn bị nộp →")}</a></div>
</div>
<img class="person" src="assets/illust/hero.svg" alt="">
</div>
</div></section>

<section class="pad" id="process" style="padding-bottom:24px"><div class="wrap">
<div class="sec-head"><div><div class="kicker">OUR PROCESS</div>{t("解説ができるまで", "Quy trình làm bài giải thích", "h2")}</div>{t("AIだけで公開することはありません。すべての解説を人が確かめてから届けます。", "Chúng tôi không bao giờ đăng bài chỉ do AI viết. Mọi bài đều được con người kiểm tra trước khi đăng.", "p")}</div>
<div class="steps">{steph}</div>
</div></section>

<section class="pad" id="new"><div class="wrap">
<div class="sec-head"><div>{t("今週、確認しておきたいこと", "Những điều cần nắm tuần này", "h2")}</div><a href="articles/index.html" style="font-size:14px;font-weight:700;text-decoration:none;display:inline-flex;gap:6px;align-items:center">{t("すべての解説", "Tất cả bài viết")}{ic("arrow", 16, "#336666", 2.2)}</a></div>
<div class="posts">{posts}</div>
</div></section>

<section style="padding:8px 0 56px" id="tools"><div class="wrap two">
<div class="cal"><div class="hd"><h2>{ic("cal", 24)}{t("来月までにやること", "Việc cần làm trước tháng sau")}</h2><a href="tools/reports/index.html" style="font-size:13px;font-weight:700;text-decoration:none">{t("報告の一覧 →", "Danh sách báo cáo →")}</a></div>
<div class="list">{dlh}</div></div>
<div class="toolbox"><div class="hd"><h2>{ic("calc", 24)}{t("すぐ使えるツール", "Công cụ dùng ngay")}</h2></div>
<div class="tools">{toolh}</div>
<p style="margin:14px 0 0;font-size:12.5px;color:#4A5656;display:flex;gap:6px;align-items:flex-start">{ic("lock", 16, "#4A5656")}{t("入力した内容はお使いのブラウザの中だけで計算・保存され、SPACE Aのサーバーには送られません。", "Dữ liệu bạn nhập chỉ được tính và lưu trong trình duyệt, không gửi về máy chủ của SPACE A.")}</p>
</div>
</div></section>

<section style="padding:8px 0 64px" id="learn"><div class="wrap">
<div class="sec-head"><div><div class="kicker">LEARN &amp; CONNECT</div>{t("読むだけで終わらせない。学んで、聞き合える。", "Không chỉ đọc. Cùng học và cùng hỏi đáp.", "h2")}</div>{t("2027年から、学びと相談の場を順に開きます。", "Từ năm 2027, chúng tôi lần lượt mở các hoạt động học tập và tư vấn.", "p")}</div>
<div class="svcs">{svch}</div>
<div class="expert"><span class="ib">{ic("scale", 30, "#FFFFFF")}</span><div class="x"><div style="display:flex;gap:8px;align-items:center">{badge("2028年〜", "Từ 2028", "warn")}<span style="font-size:13px;font-weight:700;color:#9FD3D3;letter-spacing:.06em">EXPERT CONSULTATION</span></div>
{t("専門家に短時間で相談する", "Tư vấn ngắn với chuyên gia", "b")}{t("弁護士・税務の専門家に、Zoomで短時間から。細かい確認や、いまの判断へのセカンドオピニオンに。", "Trao đổi ngắn qua Zoom với luật sư, chuyên gia thuế. Phù hợp để kiểm tra chi tiết hoặc lấy ý kiến thứ hai.", "p")}</div></div>
</div></section>

<section class="team" id="team"><div class="wrap">
<div><div class="kicker">OUR TEAM</div>
<h2>{t("つくっているのは、", "Người làm ra trang này là")}<br>{t("ベトナムで働くHRの仲間です。", "những người làm HR tại Việt Nam.")}</h2>
{t("私たち自身も、現場で法令の変化に戸惑ってきました。だからこそ、むずかしい条文を「今日なにをすればいいか」がわかる言葉に直してお届けします。", "Chính chúng tôi cũng từng bối rối trước những thay đổi của pháp luật. Vì vậy, chúng tôi chuyển các điều luật khó thành lời dễ hiểu: “hôm nay cần làm gì”.", "p")}
<div style="margin-top:18px;font-size:13px;color:#4A5656">{t("運営：SPACE A Co.,Ltd（ダナン）", "Vận hành: SPACE A Co.,Ltd (Đà Nẵng)")}</div>
<div style="margin-top:6px;font-size:11.5px;color:#6A7777">{t("※写真はイメージです（Unsplash）。公開時は実際のスタッフの写真に差し替えます。", "* Ảnh minh họa (Unsplash). Sẽ thay bằng ảnh nhân viên thật khi ra mắt chính thức.")}</div>
</div>
<div class="members">{teamh}</div>
</div></section>

<section class="pad" id="comm"><div class="wrap comm">
<div class="dark"><img src="assets/img/community.jpg" alt="" loading="lazy"><div><div class="kicker" style="color:#9FD3D3">HR COMMUNITY</div>
{t("同じ悩みを持つHR担当者と、気軽に聞き合える場所。", "Nơi người làm HR cùng chung trăn trở dễ dàng hỏi đáp lẫn nhau.", "b")}
{t("2027年に開始予定です。始まったら、このサイトでお知らせします。", "Dự kiến bắt đầu năm 2027. Chúng tôi sẽ thông báo trên trang này.", "p")}</div></div>
<div class="note">{t("SPACE Aのクライアントの皆さまへ", "Gửi khách hàng của SPACE A", "div", ' style="font-size:13px;font-weight:700;color:#B9722E"')}
{t("このサイトは試用版です", "Trang này là bản dùng thử", "div", ' style="font-size:20px;font-weight:900;color:#336666"')}
{t("使ってみて「ここが分かりにくい」「この書類もほしい」と感じたことを、SPACE Aの担当者にお知らせください。いただいたご意見をもとに改良していきます。", "Nếu thấy chỗ nào khó hiểu hoặc cần thêm loại văn bản nào, vui lòng báo cho người phụ trách của SPACE A. Chúng tôi sẽ cải tiến dựa trên ý kiến của bạn.", "div", ' style="font-size:14.5px;color:#4A5656;line-height:1.8"')}
</div>
</div></section>
"""
    return page("ベトナムのHR担当者のための法令と実務のサイト", body, depth=0,
                desc="ベトナムのHR担当者向けに、最新の法令を日越で解説し、計算ツール・報告スケジュール・書類作成を提供します。")


def list_page(items):
    cards = "".join(article_card(d, "../") for d in items) or empty_card("../")
    body = (f'<div class="page-head"><div class="wrap"><div class="kicker">ARTICLES</div>{t("法令の解説", "Bài giải thích pháp luật", "h1")}'
            f'{t("承認済みの解説だけを掲載しています。", "Chỉ đăng các bài đã được duyệt.", "p", " class=\"sub\"")}</div></div>'
            f'<section class="pad"><div class="wrap"><div class="posts">{cards}</div></div></section>')
    return page("法令の解説", body, depth=1)


def legal_page():
    items = [
        ("本サイトの情報は、公開されている法令をもとにした一般的な解説です。法的助言ではありません。", "Thông tin trên trang là giải thích chung dựa trên văn bản pháp luật đã công bố, không phải tư vấn pháp lý."),
        ("計算ツール・書類作成は作成の補助です。内容の確認、最終的な判断、提出の責任はご利用の会社にあります。", "Công cụ tính toán và lập văn bản chỉ mang tính hỗ trợ. Việc kiểm tra nội dung, quyết định cuối cùng và trách nhiệm nộp thuộc về doanh nghiệp sử dụng."),
        ("重要な判断や提出の前には、社内の担当者や専門家（弁護士など）にご確認ください。", "Trước khi quyết định hoặc nộp hồ sơ quan trọng, vui lòng xác nhận với người phụ trách nội bộ hoặc chuyên gia (luật sư...)."),
        ("記事や書類の文面にはAIが作成を補助したものが含まれます。公開前に担当者が確認しています。", "Một số bài viết và văn bản được AI hỗ trợ soạn thảo và đã được người phụ trách kiểm tra trước khi đăng."),
        ("各記事には根拠となる法令と出典、確認日を表示します。法令の改正により内容が古くなる場合があります。", "Mỗi bài viết ghi rõ căn cứ pháp lý, nguồn và ngày kiểm tra. Nội dung có thể không còn phù hợp khi pháp luật thay đổi."),
        ("計算ツール・書類作成に入力した内容は、お使いのブラウザの中だけで処理され、SPACE Aのサーバーには送信・保存されません。", "Dữ liệu nhập vào công cụ chỉ được xử lý trong trình duyệt của bạn, không được gửi hay lưu trên máy chủ của SPACE A."),
    ]
    lis = "".join(t(a, b, "li") for a, b in items)
    body = (f'<div class="page-head"><div class="wrap">{badge("案：弁護士確認中", "Bản dự thảo: đang được luật sư kiểm tra", "warn")}'
            f'{t("ご利用について", "Điều khoản sử dụng", "h1")}</div></div>'
            f'<section class="pad"><div class="wrap"><ul style="line-height:1.9">{lis}</ul></div></section>')
    return page("ご利用について", body, depth=1)


def main():
    items = load_articles()
    for sub in ("articles", "legal", "data"):
        (SITE / sub).mkdir(parents=True, exist_ok=True)
    (SITE / "index.html").write_text(index_page(items), encoding="utf-8")
    (SITE / "articles" / "index.html").write_text(list_page(items), encoding="utf-8")
    for d in items:
        (SITE / "articles" / f'{d["id"]}.html').write_text(article_page(d), encoding="utf-8")
    (SITE / "legal" / "index.html").write_text(legal_page(), encoding="utf-8")
    summary = [{k: d.get(k) for k in ("id", "title_ja", "title_vi", "lead_ja", "lead_vi", "deadline", "approved")} for d in items]
    (SITE / "data" / "articles.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(items)}本の記事でサイトを作りました（下書きを含む: {INCLUDE_DRAFTS}）")


if __name__ == "__main__":
    main()
