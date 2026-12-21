# Cloudflare Pages とつなぐ手順

所要時間：10分ほど。Cloudflare の無料プランで足ります。

## 1. Pages のプロジェクトを作る
1. Cloudflare にログインし、左のメニューから「Workers & Pages」を開く
2. 「Create」→「Pages」→「Connect to Git」を選ぶ
3. GitHub を選び、`rarara-a/space-a-hr-site` へのアクセスを許可する（このリポジトリだけを選べば十分）
4. リポジトリ `space-a-hr-site` を選んで「Begin setup」

## 2. 設定する値
| 項目 | 値 |
|---|---|
| Project name | `space-a-hr`（URLの一部になる。例：space-a-hr.pages.dev） |
| Production branch | `main` |
| Framework preset | None |
| Build command | （空欄のまま） |
| Build output directory | `site` |

「Save and Deploy」を押すと、1〜2分で `https://space-a-hr.pages.dev` で見られるようになります。
以後、GitHub の `main` に変更が入るたびに自動で公開されます。

## 3. 試用期間中は閲覧できる人を限定する（おすすめ）
クライアントに見せる前に、Cloudflare Access で閲覧を限定します。
1. Pages のプロジェクト →「Settings」→「General」→「Access policy」で「Enable」
2. 閲覧を許可するメールアドレス（SPACE A の社員と、試用するクライアントの担当者）を登録
3. 許可された人は、メールに届くコードでログインして見られる

※ ここで登録するメールアドレスは Cloudflare が管理するもので、サイトの利用者データとしては集めません。

## 4. 独自ドメイン（.vn）を使う場合（後で）
.vn ドメインを取得したら、Pages のプロジェクト →「Custom domains」から追加します。
DNS を Cloudflare で管理すれば、利用者から見た URL を変えずに、後で公開先（サーバー）を移せます。

## （別の方法）Workers として作った場合
最近の Cloudflare では「Create application」から Workers 用の画面になることがあります。その場合もこのリポジトリはそのまま公開できます（`wrangler.jsonc` が site/ を公開する設定）。
| 項目 | 値 |
|---|---|
| Build command | 空欄 |
| Deploy command | `npx wrangler deploy` |

デプロイが終わったら、Worker の「Settings」→「Domains & Routes」で `workers.dev` を「Enable」にすると、`https://space-a-hr-site.（アカウント名）.workers.dev` で見られます。
Worker の名前を `space-a-hr-site` 以外にした場合は、`wrangler.jsonc` の `name` をその名前に合わせる。

## うまくいかないとき
- ページが真っ白：Build output directory が `site` になっているか確認
- 古いページが出る：「Deployments」で最新のデプロイが成功しているか確認
