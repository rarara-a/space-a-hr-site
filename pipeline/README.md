# HR法令ブリーフ 自動コンテンツの流れ（Ver0.1）

TODO 1A-01・1A-03・1A-05 の仕組みです。法令の収集 → AIで記事の下書き → 人が確認 → SNS・メルマガの文面、までを行います。

```
公式サイト ──(毎週月曜・自動)──▶ data/candidates.json（候補）
                                    │ 人が確認して法令データベースに「確定」で登録
                                    ▼
law_db.json ──(draft.py article)──▶ drafts/ID.json（記事の下書き・日越）
                                    │ review_checklist.md で確認 → approved: true
                                    ▼
                 (draft.py sns) ──▶ drafts/ID_sns.json（Facebook・Zalo・メルマガ）
```

## ファイル
| ファイル | 役割 |
|---|---|
| collect.py | 公式サイトの新着からHR関係の法令を拾い、候補に追加する（重複は入れない） |
| sources.json | 収集元の一覧。**一覧ページのURLとCSSセレクタは未設定（TO_CONFIRM）**。1A-02の利用規約の確認と合わせて決める |
| draft.py | Claude APIで記事とSNS文面を作る。「確定」の法令だけ、承認済みの記事だけを使う |
| prompts/article.md・sns.md | AIへの指示。数字を作らない・煽らない・出典を載せる |
| review_checklist.md | 公開前の確認チェックリスト（1A-04の叩き台） |
| .github/workflows/weekly.yml | 毎週月曜7:00（ベトナム時間）に収集を自動実行 |
| sample/ | 政令283/2026（L-008）で作った見本 |

## 始め方
1. GitHubに非公開リポジトリを作り、このフォルダを置く
2. sources.json の `item_selector` を決める（開発担当）
3. 法令データベースの「法令サンプル」シートを law_db.json として書き出す
4. 環境変数 `ANTHROPIC_API_KEY` を設定（GitHubならSecretsに登録）
5. `pip install requests beautifulsoup4 feedparser anthropic`

## 確認・承認の流れ（2026-12-22〜）
GitHubを触らずに確認できるよう、**確認画面「記事の確認・承認」**（Claudeの共有ページ）を使う。

1. Claudeが法令データベースの「確定」データから、記事の下書き（日越）を作り、確認画面に登録する
2. 現地スタッフが確認画面で、原文と照らしてチェックリスト12項目（事実・表現・SNS/図解/ショート）に印を付け、必要なら本文・投稿・台本を直す
3. 罰則・税・外国人雇用の記事は、弁護士確認の欄にも印を付ける（弁護士名・確認日をメモ）
4. 「承認する」を押す（迷ったら「差し戻す」で理由を書く）
5. 承認済みの下書きを `python pipeline/publish_approved.py drafts.jsonl` で content/articles に書き出し、build.py → push で公開。確認画面の状態を「公開済み」にする（当面はClaudeが行う）

publish_approved.py は書き出す前に、承認・チェック12項目・弁護士確認がそろっているかをもう一度確かめる。
サイトには確認日と根拠（文書番号）を表示し、確認した人の名前は出さない。

## 決まりごと（法令データベースの運用ルールと同じ）
- 自動収集は政府の公式サイトだけ
- AIだけで公開しない。人の確認を通った記事だけがSNS・メルマガに進む
- 罰則・税・外国人雇用の記事は弁護士確認（`needs_lawyer: true`）


## 図解画像（1A-12）

承認済みの記事から、日越の図解画像を作る。

```
python3 pipeline/visuals/figures.py          # 承認済みの記事すべて → site/assets/figures/
```

- 1記事・1言語ごとに、正方形（1080×1080：SNS・記事の中）と横長（1200×630：リンクの画像）を作る。
- テンプレートは記事の figure.type で選ぶ（金額表・比較・その他はチェックリスト）。期限カード・手順・ひとことは次の版で足す。
- 絵は `pipeline/visuals/illust.py` の素材セットだけを使う（記事ごとにAIで絵を作らない）。タッチ・色はTODO 1A-10で決める。
- 枠に収まらない画像は作らずに止まる。文字を小さくしてごまかさず、確認画面で文を短くしてもらう（図解用の短い「やること」は figure_todo_ja / figure_todo_vi）。
- 画像には必ず「HR LAW BRIEF・根拠の文書番号・確認日・法的助言ではありません」が入る。
- 当面は、承認済みの記事を公開するときにClaudeが手元で動かして画像もコミットする（GitHub Actionsで動かすのは、フォント〈Noto Sans CJK JP・Inter〉の入れ方を決めてから）。
