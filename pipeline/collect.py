"""法令の自動収集（1A-01）

公式サイトの新着一覧から、HRに関係しそうな法令を「候補」として data/candidates.json に追加する。
- 収集元は政府の公式サイトだけ（運用ルール2）。sources.json で管理する。
- 同じ文書番号は二度入れない。
- 人が確認するまで「候補」のまま。サイト・SNSには出さない。

使い方: python collect.py
"""
import json, re, sys, datetime, pathlib
import requests
from bs4 import BeautifulSoup

try:
    import feedparser  # RSSのときだけ使う
except ImportError:
    feedparser = None

ROOT = pathlib.Path(__file__).parent
DATA = ROOT / "data" / "candidates.json"
SOURCES = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))

# HRに関係するキーワード（ベトナム語）。当たった語を記録し、影響度の下書きに使う
KEYWORDS = {
    "賃金・労働条件": ["lao động", "tiền lương", "lương tối thiểu", "làm thêm giờ", "hợp đồng lao động", "nội quy lao động"],
    "社会保険": ["bảo hiểm xã hội", "bảo hiểm y tế", "bảo hiểm thất nghiệp"],
    "税": ["thuế thu nhập cá nhân", "giảm trừ gia cảnh", "chứng từ khấu trừ"],
    "労働組合": ["công đoàn", "kinh phí công đoàn"],
    "個人データ": ["dữ liệu cá nhân"],
    "外国人雇用": ["người lao động nước ngoài", "giấy phép lao động"],
    "労働安全": ["an toàn, vệ sinh lao động", "an toàn vệ sinh lao động", "tai nạn lao động"],
    "罰則": ["xử phạt vi phạm hành chính"],
}
DOC_NO = re.compile(r"\b\d{1,4}/\d{4}/[A-ZĐ0-9\-]+\b")
HEADERS = {"User-Agent": "SPACE-A-HR-Brief/0.1 (+contact: info@example.vn)"}


def fetch_items(src):
    """収集元から (タイトル, URL, 日付) の一覧を返す"""
    if src["type"] == "rss":
        if feedparser is None:
            raise RuntimeError("feedparser が必要です: pip install feedparser")
        feed = feedparser.parse(src["url"])
        return [(e.get("title", ""), e.get("link", ""), e.get("published", "")) for e in feed.entries]
    html = requests.get(src["url"], headers=HEADERS, timeout=30).text
    soup = BeautifulSoup(html, "html.parser")
    items = []
    for a in soup.select(src["item_selector"]):
        title = a.get_text(" ", strip=True)
        href = a.get("href", "")
        if href.startswith("/"):
            href = src["base"] + href
        items.append((title, href, ""))
    return items


def classify(title):
    t = title.lower()
    hits = [field for field, words in KEYWORDS.items() if any(w in t for w in words)]
    return hits


def main():
    DATA.parent.mkdir(exist_ok=True)
    cands = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else []
    known = {c["doc_no"] for c in cands if c.get("doc_no")} | {c["url"] for c in cands}
    added, today = 0, datetime.date.today().isoformat()
    for src in SOURCES:
        if src.get("item_selector") == "TO_CONFIRM":
            print(f"[未設定] {src['name']}: 一覧のURLとセレクタを確認してください", file=sys.stderr)
            continue
        try:
            items = fetch_items(src)
        except Exception as e:  # 1つの収集元が落ちても他は続ける
            print(f"[skip] {src['name']}: {e}", file=sys.stderr)
            continue
        for title, url, date in items:
            fields = classify(title)
            if not fields:
                continue
            m = DOC_NO.search(title)
            doc_no = m.group(0) if m else ""
            if (doc_no and doc_no in known) or url in known:
                continue
            cands.append({
                "doc_no": doc_no, "title_vi": title, "url": url, "published": date,
                "fields": fields, "source": src["name"], "collected": today,
                "status": "候補",  # 人が確認して「確定」にする
            })
            known.update({doc_no, url})
            added += 1
    DATA.write_text(json.dumps(cands, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"新しい候補: {added}件（合計 {len(cands)}件）")


if __name__ == "__main__":
    main()
