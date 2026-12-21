#!/usr/bin/env python3
"""HRサイトの静的ページを作るスクリプト。

content/articles/*.json（承認済みの記事）から、次のファイルを site/ に書き出す。
- site/index.html          トップページ（最新記事・無料の道具・書類）
- site/articles/index.html 記事一覧
- site/articles/<ID>.html  記事ページ（日越）
- site/legal/index.html    ご利用について（免責）
- site/data/articles.json  記事の一覧データ

使い方：python3 build.py
- 承認済み（"approved": true）の記事だけを公開する。
- 試用期間中は --include-drafts を付けると未承認の記事も「下書き」として出す（関係者の確認用）。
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

BRAND_JA = "SPACE A HR"
BRAND_VI = "SPACE A HR"
E = html.escape


def t(ja, vi, tag="span", attrs=""):
    """日越の両方を持つ要素。表示はlang.jsが切り替える。"""
    return f'<{tag}{attrs} data-ja="{E(ja)}" data-vi="{E(vi)}">{E(ja)}</{tag}>'


def page(title_ja, body, depth=0, desc=""):
    up = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{E(title_ja)} | {BRAND_JA}</title>
<meta name="description" content="{E(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700;900&family=Be+Vietnam+Pro:wght@400;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/site.css">
<script src="{up}assets/lang.js"></script>
</head>
<body>
<div class="trial">{t("試用版：SPACE Aのクライアント向けに公開しています。内容は確認中のものを含みます。", "Bản dùng thử: dành cho khách hàng của SPACE A. Một số nội dung đang được kiểm tra.")}</div>
<header class="top"><div class="wrap">
<a class="brand" href="{up}index.html">{BRAND_JA}</a>
<nav>
<a href="{up}articles/index.html">{t("法令の記事", "Bài viết pháp luật")}</a>
<a href="{up}tools/calc/index.html">{t("計算ツール", "Công cụ tính")}</a>
<a href="{up}tools/reports/index.html">{t("報告スケジュール", "Lịch báo cáo")}</a>
<a href="{up}tools/docs/index.html">{t("書類作成", "Lập văn bản")}</a>
</nav>
<div class="lang" role="group" aria-label="言語 / Ngôn ngữ"><button type="button" data-l="ja" aria-pressed="true">日本語</button><button type="button" data-l="vi" aria-pressed="false">Tiếng Việt</button></div>
</div></header>
<main>
{body}
</main>
<footer><div class="wrap">
<p>{t("このサイトの情報は、公開されている法令をもとにした一般的な解説と、書類作成の補助です。法的助言ではありません。最終的な判断と提出の責任はご利用の会社にあります。重要な判断は、社内の担当者や専門家にご確認ください。", "Thông tin trên trang là giải thích chung dựa trên văn bản pháp luật đã công bố và công cụ hỗ trợ soạn hồ sơ, không phải tư vấn pháp lý. Quyết định cuối cùng và trách nhiệm nộp hồ sơ thuộc về doanh nghiệp sử dụng. Vui lòng xác nhận với người phụ trách nội bộ hoặc chuyên gia trước khi quyết định.")}</p>
<p><a href="{up}legal/index.html">{t("ご利用について", "Điều khoản sử dụng")}</a> ｜ © SPACE A Co., Ltd.</p>
</div></footer>
</body>
</html>
"""


def load_articles():
    items = []
    for p in sorted(CONTENT.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("approved") or INCLUDE_DRAFTS:
            items.append(d)
    items.sort(key=lambda d: d.get("deadline", ""), reverse=True)
    return items


def badge(d):
    if not d.get("approved"):
        return t("下書き（確認中）", "Bản nháp (đang kiểm tra)", "span", ' class="tag warn"')
    if d.get("needs_lawyer"):
        return t("弁護士確認済み", "Luật sư đã kiểm tra", "span", ' class="tag"')
    return t("確認済み", "Đã kiểm tra", "span", ' class="tag"')


def as_list(v):
    if isinstance(v, list):
        return v
    if isinstance(v, str) and v.startswith("["):
        try:
            return json.loads(v.replace("'", '"'))
        except json.JSONDecodeError:
            return [v]
    return [v] if v else []


def article_card(d, up=""):
    return (f'<a class="card" href="{up}articles/{E(d["id"])}.html">{badge(d)}'
            f'{t(d["title_ja"], d["title_vi"], "h3")}'
            f'{t(d["lead_ja"], d["lead_vi"], "p")}</a>')


def article_page(d):
    rows = (d.get("figure") or {}).get("rows") or []
    table = ""
    if rows:
        head = "".join(f"<th>{E(c)}</th>" for c in rows[0])
        body = "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
        table = f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"
    todo_ja = as_list(d.get("todo_ja"))
    todo_vi = as_list(d.get("todo_vi"))
    todos = "".join(t(a, todo_vi[i] if i < len(todo_vi) else a, "li") for i, a in enumerate(todo_ja))
    srcs = "".join(f'<li><a href="{E(u)}" rel="noopener">{E(u)}</a></li>' for u in as_list(d.get("sources")))
    body = f"""<div class="wrap"><article class="post">
{badge(d)}
{t(d["title_ja"], d["title_vi"], "h1")}
<p class="sub">{t(d["title_vi"], d["title_ja"])}</p>
{t(d["lead_ja"], d["lead_vi"], "p")}
{table}
<h2>{t("会社がやること", "Doanh nghiệp cần làm")}</h2>
<ul class="todo">{todos}</ul>
<h2>{t("出典", "Nguồn")}</h2>
<ul>{srcs}</ul>
<p class="note">{t(d.get("disclaimer_ja", ""), d.get("disclaimer_vi", ""))}</p>
</article></div>"""
    return page(d["title_ja"], body, depth=1, desc=d["lead_ja"])


def index_page(items):
    latest = "".join(article_card(d) for d in items[:6]) or t(
        "記事は準備中です。", "Bài viết đang được chuẩn bị.", "p")
    body = f"""<div class="hero"><div class="wrap">
{t("ベトナムのHR担当者のための、法令と実務のサイト", "Trang pháp luật và thực tiễn cho người làm HR tại Việt Nam", "h1")}
{t("最新の法令を日本語とベトナム語で分かりやすく。計算ツール・報告スケジュール・書類作成も無料で使えます。", "Pháp luật mới nhất bằng tiếng Nhật và tiếng Việt, dễ hiểu. Có thể dùng miễn phí công cụ tính toán, lịch báo cáo và lập văn bản.", "p")}
</div></div>
<section><div class="wrap">
<h2>{t("最新の法令の記事", "Bài viết pháp luật mới")}</h2>
<div class="cards">{latest}</div>
<p><a href="articles/index.html">{t("記事の一覧へ →", "Xem tất cả bài viết →")}</a></p>
</div></section>
<section style="background:#F7F1E8"><div class="wrap">
<h2>{t("無料で使える道具", "Công cụ miễn phí")}</h2>
<div class="cards">
<a class="card" href="tools/calc/index.html">{t("計算ツール", "Công cụ tính toán", "h3")}{t("最低賃金・手取り・残業代・社会保険・深夜労働・退職手当を計算", "Tính lương tối thiểu, lương thực nhận, làm thêm giờ, BHXH, làm đêm, trợ cấp thôi việc", "p")}</a>
<a class="card" href="tools/reports/index.html">{t("年次報告のスケジュールと提出準備", "Lịch và chuẩn bị báo cáo định kỳ", "h3")}{t("年末〜1月の行政報告の期限・提出先と、入力欄に写す数字の準備", "Hạn nộp, nơi nộp các báo cáo cuối năm và chuẩn bị số liệu", "p")}</a>
<a class="card" href="tools/docs/index.html">{t("書類のかんたん作成", "Lập văn bản nhanh", "h3")}{t("項目を入れると日越の書類ができる。ベトナムの書式でWord・PDFに", "Nhập thông tin để tạo văn bản song ngữ theo thể thức Việt Nam, tải Word/PDF", "p")}</a>
</div>
<p class="note">{t("入力した内容はお使いのブラウザの中だけで計算・保存され、SPACE Aのサーバーには送られません。", "Dữ liệu bạn nhập chỉ được tính và lưu trong trình duyệt của bạn, không gửi về máy chủ của SPACE A.")}</p>
</div></section>"""
    return page("ベトナムのHR担当者のための法令と実務のサイト", body, depth=0,
                desc="ベトナムのHR担当者向けに、最新の法令を日越で解説し、計算ツール・報告スケジュール・書類作成を提供します。")


def list_page(items):
    cards = "".join(article_card(d, "../") for d in items) or t("記事は準備中です。", "Bài viết đang được chuẩn bị.", "p")
    body = f'<section><div class="wrap"><h2>{t("法令の記事", "Bài viết pháp luật")}</h2><div class="cards">{cards}</div></div></section>'
    return page("法令の記事", body, depth=1)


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
    body = f"""<section><div class="wrap">
<h2>{t("ご利用について", "Điều khoản sử dụng")}</h2>
<p class="tag warn">{t("案：弁護士確認中", "Bản dự thảo: đang được luật sư kiểm tra")}</p>
<ul>{lis}</ul>
</div></section>"""
    return page("ご利用について", body, depth=1)


def main():
    items = load_articles()
    (SITE / "articles").mkdir(parents=True, exist_ok=True)
    (SITE / "legal").mkdir(parents=True, exist_ok=True)
    (SITE / "data").mkdir(parents=True, exist_ok=True)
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
