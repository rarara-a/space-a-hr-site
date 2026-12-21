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

## 決まりごと（法令データベースの運用ルールと同じ）
- 自動収集は政府の公式サイトだけ
- AIだけで公開しない。人の確認を通った記事だけがSNS・メルマガに進む
- 罰則・税・外国人雇用の記事は弁護士確認（`needs_lawyer: true`）
