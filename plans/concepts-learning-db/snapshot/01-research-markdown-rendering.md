---
type: Plan Step
status: planning-breakdown
---

# Step 1: concepts の Markdown をブラウザで表示する方法の調査

> [00-overview.md](00-overview.md) の続き。このステップではコードは書かない。結論は [02-concepts-format.md](02-concepts-format.md)・[05-browser-runtime.md](05-browser-runtime.md) の本文へ直接反映する。

## やること

interactive-learning のランタイム（Python 標準ライブラリの HTTP サーバ + 素の JS、外部依存なし、ループバックのみ）で、concepts の章ファイルを読み物として表示する手段を決める。表示に要る要素は、見出し・段落・表・コードブロック・相対リンク（章間・トピック間）・画像（`assets/`）・Mermaid（43 ファイルが使用）・トピックの `index.html`（2 件）。

## 調査観点

- **Markdown → HTML をどこでやるか**: (A) ブラウザ側で同梱 JS（`marked` / `markdown-it` など）、(B) Python 側（標準ライブラリだけの自前変換、または `uv run` の PEP 723 依存で `markdown-it-py` など）。判断軸: オフラインで動くか、GFM の表・コードフェンスへの対応、HTML のサニタイズ（教材内の生 HTML をどう扱うか）、依存を増やす重さ。
- **Mermaid**: `mermaid.min.js` を `learning/app/web/vendor/` に同梱する場合のサイズ・ライセンス（MIT か）・更新手順。同梱しない場合の代替（コードブロックのまま見せる）。
- **CSP との両立**: 既存サーバは全応答に `default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'` を付けている（`scripts/learning.py` 236 行付近）。Mermaid はインラインの `<style>`・style 属性を差し込むので `style-src` で弾かれうる。`frame-ancestors 'none'` のままでは `index.html` を iframe に出せない。CSP をルート（章画面・教材配信・API）ごとに分けるか、`style-src` だけ緩めるか（`'unsafe-inline'` の範囲と影響）を決める。
- **用語のクリック**: 既存の reading ブロックの「用語ボタン → ダイアログ」を、Markdown から作る方法（章末の `## 用語` 節の定義を、本文中の最初の出現にだけリンクする、など）が実装可能な規模か。
- **相対リンクと画像**: サーバが `concepts/knowledge/` を読み取り専用で配信するときのパスの解決、ディレクトリ外への参照（`..` 抜け）の防ぎ方。`index.html` はそのまま配信してよいか（ローカル JS の実行を許すことになる）。
- **章の中の位置**: 読みかけの位置（最後に開いた見出し）を記録する価値と手間。不要なら記録しない。
- 調べ物は `web-lookup` スキル（ライブラリ API は `ctx`、その他 `tav`）を使う。

## 調査結果

（実行時に記入。要約 + 参照 URL。採った案と、Step2・Step5 へ反映した内容を書く）

## 進め方

- **実行主体**: メインエージェント。ライブラリのサイズ・ライセンス確認だけならサブエージェントに委任してよい（採否はメインが決める）。
- **TODO化**: 調査観点ごとに1項目。結論を Step2・Step5 に反映したら完了。
