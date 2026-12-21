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
