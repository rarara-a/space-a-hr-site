# SPACE A HRサイト（試用版）

ベトナムのHR担当者向けに、法令の解説と、計算ツール・報告スケジュール・書類作成を提供するサイトです。
STEP-1（3つの機能）の土台として、まず SPACE A の既存の日系クライアントに使ってもらう試用版から始めます。

- 公開先：Cloudflare Pages（`site/` フォルダをそのまま公開）
- コード管理：このリポジトリ（非公開）
- 方針：利用者の個人情報はまだ集めない。集める段階でベトナム国内のサーバーを検討する（2026-12-21 弁護士の中間回答）

## フォルダの中身

| フォルダ・ファイル | 役割 |
|---|---|
| `site/` | 公開されるページ一式。Cloudflare Pages はここを公開する |
| `site/ja/` | 日本語版のページ（`build.py` が作る。手で直さない）。ベトナム語版はサイトのルート（`/`） |
| `site/sitemap.xml` | 検索エンジン向けのページ一覧（日越の対応つき。`build.py` が作る） |
| `site/tools/calc/` | 計算ツール（最低賃金・手取り・残業代・社会保険・深夜労働・退職手当） |
| `site/tools/reports/` | 年次報告のスケジュールと提出準備 |
| `site/tools/docs/` | 書類のかんたん作成（日越・ベトナム書式・Word/PDF） |
| `site/_headers` `site/robots.txt` | 試用期間中は検索エンジンに載せない設定 |
| `content/articles/` | 記事のデータ（JSON）。`"approved": true` の記事だけが公開される |
| `build.py` | 記事のデータからページを作る（Pythonの標準機能だけで動く） |
| `pipeline/` | 法令の自動収集とAIの下書き（TODO 1A-01・1A-03・1A-05）。詳しくは `pipeline/README.md` |
| `.github/workflows/build.yml` | 記事が変わったら自動でページを作り直す |
| `.github/workflows/collect.yml` | 法令の自動収集。収集元の利用規約の確認（1A-02）が済むまでは手動実行だけ |
| `docs/SETUP_Cloudflare.md` | Cloudflare Pages とつなぐ手順 |
| `docs/PORTABILITY.md` | 後でベトナム国内のサーバーへ引っ越しやすくするための決めごと |

## 言語とURL（SEOのため。2026-12-23決定）

- サイトは1つ。言語ごとにURLを分ける：ベトナム語（メイン）＝ `/`、日本語＝ `/ja/`
  - 例：`/articles/L-001.html` と `/ja/articles/L-001.html`
- 各ページに hreflang（もう一方の言語版の場所）と canonical を入れる。x-default はベトナム語
- 文言は今までどおり `build.py` の `t("日本語", "ベトナム語")` で両方書く。本文にはその言語の文が入る
- 右上の「Tiếng Việt／日本語」は、同じページのもう一方の言語版へのリンク
- 手で作ったツール（`site/tools/calc` `reports` `docs`）は、`build.py` が言語の設定と hreflang を差し込み、日本語版の写しを `site/ja/tools/` に作る。ツールを直すときは `site/tools/<名前>/index.html` を直してから `python3 build.py`
- 公開するURLの先頭は `build.py` の `SITE_URL`（または環境変数 `SITE_URL`）。独自ドメインが決まったら変える
- 一般公開のときは、`_headers` と `robots.txt` の noindex を外し、`robots.txt` に `Sitemap: <SITE_URL>/sitemap.xml` を足す

## トピック・ハブ（基本の法令）

- `content/topics/<テーマ>.json` に1テーマ1ファイル。`"approved": true` のものだけ `/topics/<テーマ>.html`（日本語は `/ja/topics/`）になる
- 15テーマの一覧は `build.py` の `HUBS`。一覧ページ（`/topics/`）では、まだないテーマは「準備中」と表示する
- 中身：いまの結論／表／会社がやること／改正の履歴／使ってみる（ツール）／関係する解説／根拠の文書／出典／注意書きと確認日
- 数字・日付は法令データベースの「確定」分からだけ入れる。`pending_ja` は確認待ちの点のメモで、ページには出さない
- 新しい法令が出たら、ハブの「いまの結論」「表」「改正の履歴」を書き換え、もう一度人の確認を受けてから出す

## 記事を公開する流れ

1. AIの下書き（`pipeline/drafts/`）を、`pipeline/review_checklist.md` で人が確認する
2. 確認が済んだら `"approved": true` にして `content/articles/` に置く
3. GitHub に反映すると、自動でページが作られ、Cloudflare に公開される

AIだけで公開しない。罰則・税・外国人雇用の記事は弁護士の確認を通す（`"needs_lawyer": true`）。

## 手元でページを確認する

```
python3 build.py                  # 承認済みの記事だけでページを作る
python3 build.py --include-drafts # 下書きも「確認中」として出す（関係者の確認用。コミットしない）
cd site && python3 -m http.server 8000   # http://localhost:8000 で確認
```

## デザインと写真
- デザインは全体図の「HRポータル サイトデザイン Ver0.3」（日本語・ベトナム語）と同じトーン。色・部品は `site/assets/site.css`
- イラスト：`site/assets/illust/`（モックアップと同じもの）
- 写真：`site/assets/img/`（Unsplash：TRAN NHU TUAN、BaljkanN4、Mimi Thian）。イメージ写真のため、公開時は実際のスタッフの写真に差し替える。クレジットはフッターに表示している

## テーマのページの絵（2026-12-24）
- 各テーマ（`content/topics/*.json`）には、文章のほかに絵のデータがあります。
  - `points`：「ひと目でわかるポイント」3つ（絵・数字・言葉。日越）。数字と言葉は「いまの結論」にある事実だけを使う
  - `todo_icons`：「会社がやること」1つずつに付ける絵の名前（素材は `pipeline/visuals/action_icons.py`）
- **結論かやることを変えたら、絵も必ず見直します。** 見直さないと `build.py` が止まり、公開されません（`visual_for` の印で判定）。
  1. `python3 pipeline/hub_visuals.py --suggest <テーマ>` で、やることの絵の候補を出す
  2. `points` と `todo_icons` を直し、下書きプレビューで人が確認する
  3. `python3 pipeline/hub_visuals.py --stamp <テーマ>` で印を付けてから承認・公開
- 新しい絵が必要なときは `action_icons.py` に足して実行します（記事ごとにAIで絵を作らない）。

## 自社チェック（ヒアリングシート）
- `tools/check/index.html`（10問）→ `tools/check/result.html`（結果）。`result.html?sample=1` でサンプルの結果。
- 会社名・個人名は聞かない。答えはブラウザの sessionStorage だけで使い、送信・保存しない。
- 結果のやること・ポイント・絵は各テーマのデータから作るので、テーマを更新すると結果も自動で変わる。
  当てはまる条件と期限の一覧は `build.py` の `check_result_page()` にある（期限を足すときはテーマのページの事実だけを使う）。

## 新法令速報（/updates/）
- `content/updates/U-<法令ID>.json`。法令DBの「確定」データだけから作り、確認画面（kind: update）で人が承認したものだけを `approved: true` で置く。
- 速報には図解・SNS・ショートを作らない。各速報は関係するテーマのページにリンクし、テーマのページにも「このテーマの最新の法令」として並ぶ。
- 載せる範囲：2025年7月1日以降に施行された、またはこれから施行される、会社の人事に関係する法令。

## 図解記事の画像
- 承認した図解記事は `python3 pipeline/visuals/figures.py --draft content/articles/ID.json --social content/social/ID.json --out site/assets/figures` で画像を作り、`site/assets/figures/` に置く（記事ページの上に横長の図解が出る。正方形はSNS用）。
- 記事の数字を直したら、画像も必ず作り直す。

## 1法令1ページ（2026-12-25 決定）
- 新しい法令は `content/updates/U-<法令ID>.json` の1ページだけにする。影響の大きい法令は、同じページに図解を足す（`figure`・`figure_vi`・`visual: true`、SNS素材は `content/social/U-<ID>.json`、画像は `site/assets/figures/U-<ID>-<言語>-wide.png`）。
- `content/articles/` の「実務の解説」は、いくつもの法令にまたがる人事の仕事（1月の行政報告の準備、テト賞与、駐在員の受け入れなど）だけに使う。1つの法令の解説はここに書かない（同じ話題のページが検索で順位を取り合うのを防ぐ）。
- 統合で移した旧URL（articles/L-001・L-031・L-021）は `build.py` の `MOVED` で速報のページへ転送する（`site/_redirects` と転送用の小さなページ）。

## 用語集と自動リンク（2026-12-25）

- 用語は `content/glossary/<slug>.json`（日越の一言説明、リンクする語 `keys_ja` / `keys_vi`、関係するテーマ）。
- `"approved": true` の用語だけ、用語ページ（`glossary/`）と一覧を作り、ほかのページにリンクを入れる。
- リンクは build.py の `gl_link()` が自動で入れる。各ページで、その用語が**最初に出てくる1か所だけ**。見出し・リンク・ボタン・バッジの中には入れない。マウスを乗せると一言説明が出る。
- 用語ページの「この言葉が出てくるページ」は、リンクを入れたときに自動で集める。
- 下書きの確認は `python3 build.py --include-drafts`（公開しない）。
