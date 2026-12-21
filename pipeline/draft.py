"""AIで図解記事とSNS投稿の下書きを作る（1A-03・1A-05）

流れ:
  1. python draft.py article L-008   … 法令データ1件から記事の下書き（日越）を drafts/L-008.json に作る
  2. 人が確認し、drafts/L-008.json の "approved" を true にする（確認チェックリストを使う）
  3. python draft.py sns L-008       … 承認済みの記事から Facebook・Zalo・メルマガの文面を作る

法令データは law_db.json（法令データベースの「法令サンプル」シートを書き出したもの）から読む。
APIキーは環境変数 ANTHROPIC_API_KEY に入れる（コードやGitHubには書かない）。
"""
import json, sys, pathlib, re
import anthropic

ROOT = pathlib.Path(__file__).parent
MODEL = "claude-sonnet-5-5"
client = anthropic.Anthropic()


def ask(prompt):
    msg = client.messages.create(model=MODEL, max_tokens=4000,
                                 messages=[{"role": "user", "content": prompt}])
    text = msg.content[0].text
    m = re.search(r"\{.*\}", text, re.S)  # 前後の説明文を除いてJSONだけ取り出す
    return json.loads(m.group(0))


def article(law_id):
    db = {r["ID"]: r for r in json.loads((ROOT / "law_db.json").read_text(encoding="utf-8"))}
    rec = db[law_id]
    if rec.get("確定状態") != "確定":
        sys.exit(f"{law_id} は「{rec.get('確定状態')}」です。確定した法令だけ記事にします。")
    tpl = (ROOT / "prompts" / "article.md").read_text(encoding="utf-8")
    out = ask(tpl.replace("{{LAW_RECORD}}", json.dumps(rec, ensure_ascii=False, indent=1)))
    out["approved"] = False  # 人が確認するまで公開しない
    out["needs_lawyer"] = rec.get("分野") in ("罰則", "税", "外国人雇用")  # 運用ルール5
    path = ROOT / "drafts" / f"{law_id}.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"下書きを作りました: {path}（確認ポイント {len(out.get('check_points', []))}件）")


def sns(law_id, url="https://example.vn/articles/" ):
    art = json.loads((ROOT / "drafts" / f"{law_id}.json").read_text(encoding="utf-8"))
    if not art.get("approved"):
        sys.exit("まだ承認されていません。確認後に approved を true にしてください。")
    tpl = (ROOT / "prompts" / "sns.md").read_text(encoding="utf-8")
    out = ask(tpl.replace("{{ARTICLE}}", json.dumps(art, ensure_ascii=False)).replace("{{URL}}", url + law_id))
    path = ROOT / "drafts" / f"{law_id}_sns.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"SNS・メルマガの文面を作りました: {path}")


if __name__ == "__main__":
    kind, law_id = sys.argv[1], sys.argv[2]
    {"article": article, "sns": sns}[kind](law_id)
