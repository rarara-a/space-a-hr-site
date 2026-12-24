"""ハブ（テーマのページ）の「絵」を、文章といっしょに更新するための道具。

決まり：いまの結論（conclusion_*）か会社がやること（todo_*）を変えたら、
  ・ひと目でわかるポイント（points：絵・数字・言葉）
  ・やることの絵（todo_icons）
も必ず見直す。見直したら --stamp で印を付ける。印が古いままだと build.py が止まり、公開されない。

使い方：
  python3 pipeline/hub_visuals.py --check            印が古いテーマを一覧にする（build.py も同じチェックをする）
  python3 pipeline/hub_visuals.py --suggest leave    やることの文から、絵の候補を出す（最後は人が決める）
  python3 pipeline/hub_visuals.py --stamp leave      絵を見直したテーマに印を付ける
"""
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOPICS = ROOT / "content" / "topics"
ICONS = ROOT / "site" / "assets" / "icons"

# 文の中の言葉 → 絵の候補（上にあるものほど優先）
KEYWORDS = [
    (("漏えい", "通報", "事故", "罰"), "alert"),
    (("同意", "契約", "付録", "規程", "マニュアル", "就業規則", "差し替え", "書く"), "doc-edit"),
    (("証明書", "電子署名", "電子で発行"), "sign"),
    (("報告", "届出", "届け", "出す", "提出"), "send"),
    (("一覧", "記録", "名簿"), "list"),
    (("計算", "割増", "控除", "税率"), "calc"),
    (("納める", "保険料", "組合費", "賃金", "給与", "手当", "月給"), "money"),
    (("期限", "カレンダー", "毎月", "年1回", "2か月前", "期日"), "calendar"),
    (("時間", "深夜", "残業"), "clock"),
    (("研修",), "training"),
    (("健康診断", "労災", "職業病"), "hospital"),
    (("個人データ", "データ"), "lock"),
    (("任命", "担当", "DPO"), "person-check"),
    (("周知", "知らせる"), "megaphone"),
    (("外国人",), "globe"),
    (("更新", "見直", "合わせる", "新しい"), "refresh"),
    (("確認", "点検"), "search"),
]


def visual_key(d):
    """絵が対応している文章の指紋。結論とやること（日越）から作る"""
    src = json.dumps([d.get("conclusion_ja"), d.get("conclusion_vi"), d.get("todo_ja"), d.get("todo_vi")], ensure_ascii=False)
    return hashlib.sha256(src.encode()).hexdigest()[:16]


def problems(d):
    """絵と文章がずれていれば、その理由を返す（なければ空）"""
    out = []
    if not d.get("points"):
        out.append("ポイント（points）がない")
    icons = {p.stem[4:] for p in ICONS.glob("act-*.svg")}
    for p in d.get("points") or []:
        if p.get("icon") not in icons:
            out.append(f"ポイントの絵 {p.get('icon')} が素材にない")
    ti = d.get("todo_icons") or []
    if len(ti) != len(d.get("todo_ja") or []):
        out.append("やることの数と絵の数が合わない")
    out += [f"やることの絵 {i} が素材にない" for i in ti if i not in icons]
    if d.get("visual_for") != visual_key(d):
        out.append("結論かやることが変わったのに、絵を見直した印（visual_for）が古い")
    return out


def suggest(text):
    for words, icon in KEYWORDS:
        if any(w in text for w in words):
            return icon
    return "search"


def main(argv):
    if not argv or argv[0] == "--check":
        bad = 0
        for f in sorted(TOPICS.glob("*.json")):
            d = json.loads(f.read_text())
            if d.get("approved") is True and problems(d):
                bad += 1
                print(d["id"], "：", "／".join(problems(d)))
        print("問題なし" if not bad else f"{bad}テーマの絵を見直してください")
        return 1 if bad else 0
    cmd, slug = argv[0], argv[1]
    f = TOPICS / f"{slug}.json"
    d = json.loads(f.read_text())
    if cmd == "--suggest":
        for t in d.get("todo_ja") or []:
            print(suggest(t), "←", t)
    elif cmd == "--stamp":
        rest = [p for p in problems(d) if "visual_for" not in p]
        if rest:
            print("先に直してください：", "／".join(rest))
            return 1
        d["visual_for"] = visual_key(d)
        f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
        print(slug, "に印を付けました")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
