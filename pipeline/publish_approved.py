"""承認済みの記事をサイト用に書き出す（1A-04）

確認画面（記事の確認・承認）で「承認済み」になった下書きを、content/articles/ID.json に書き出す。
SNS・メルマガ・ショート台本・ベトナム語の図解データは content/social/ID.json に分けて書き出す（サイトのページには出さない）。
書き出したあと build.py を動かすと記事ページができ、push すると Cloudflare に公開される。

使い方: python pipeline/publish_approved.py drafts.jsonl
  drafts.jsonl … 確認画面の共有データ（drafts）を1行1件のJSONで書き出したもの

ここでもう一度、次の条件をすべて満たすかを確かめる。1つでも欠けたら書き出さない。
- 状態が「承認済み」で、承認した人と日時がある
- チェックリスト12項目（事実6・表現3・SNS/図解/ショート3）がすべて付いている
- 弁護士確認が必要な記事（罰則・税・外国人雇用）は、弁護士確認にも印がある
"""
import json, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "articles"
SOC = ROOT / "content" / "social"
CHECKS = ["f1", "f2", "f3", "f4", "f5", "f6", "e1", "e2", "e3", "s1", "s2", "s3"]
# SNS・メルマガ・ショート・図解（ベトナム語）の項目。content/social/ID.json に書き出し、投稿と画像・動画づくりに使う
SOCIAL = ["id", "summary_ja", "summary_vi", "figure_vi", "figure_todo_ja", "figure_todo_vi", "facebook_vi", "zalo_vi", "newsletter", "short"]
# サイトに出す項目だけ。確認した人の名前・コメント・記録は出さない
KEEP = ["id", "law_no", "title_ja", "title_vi", "lead_ja", "lead_vi", "figure", "todo_ja", "todo_vi", "deadline",
        "impact", "sources", "disclaimer_ja", "disclaimer_vi", "needs_lawyer", "lawyer_ok", "reviewed_at", "thumb"]


def ok(d):
    why = []
    if d.get("status") != "approved":
        why.append("承認済みではない")
    if not d.get("reviewed_by") or not d.get("reviewed_at"):
        why.append("承認した人・日時がない")
    miss = [c for c in CHECKS if not (d.get("checks") or {}).get(c)]
    if miss:
        why.append("チェック未完了: " + ",".join(miss))
    if d.get("needs_lawyer") and not d.get("lawyer_ok"):
        why.append("弁護士確認がない")
    return why


def main(path):
    done = []
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        d = row.get("data", row)
        why = ok(d)
        if why:
            if d.get("status") == "approved":
                print(f"[書き出さない] {d.get('id')}: {' / '.join(why)}")
            continue
        art = {k: d[k] for k in KEEP if k in d}
        art["approved"] = True
        (OUT / f"{d['id']}.json").write_text(json.dumps(art, ensure_ascii=False, indent=1), encoding="utf-8")
        soc = {k: d[k] for k in SOCIAL if k in d}
        if len(soc) > 1:
            SOC.mkdir(parents=True, exist_ok=True)
            (SOC / f"{d['id']}.json").write_text(json.dumps(soc, ensure_ascii=False, indent=1), encoding="utf-8")
        done.append(d["id"])
    print("書き出した記事:", ", ".join(done) or "なし")


if __name__ == "__main__":
    main(sys.argv[1])
