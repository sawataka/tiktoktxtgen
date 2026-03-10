# TikTok Text Generator

Google Gemini APIを活用し、ネット記事をSNS向けの短文に自動変換するWebアプリケーション。

## 概要

このアプリケーションは、ユーザーが提供したテキスト記事を分析し、以下の3つの成果物を自動生成します：

1. **要約とインサイト** - 記事の重要ポイントと実務的な洞察（300-400字）
2. **SNS論点抽出** - 議論が生じやすい視点を3-4点リスト化
3. **SNS投稿文** - 上記を統合した160-300字の投稿用テキスト

## 機能

- 🚀 Web UIでのシンプルなテキスト入力
- ✨ Google Gemini APIによる高精度な自動分析
- 📊 3つの異なる観点からの情報抽出
- 📋 ワンクリックコピー機能
- 📱 モバイル対応レスポンシブデザイン

## 必要な環境

- Python 3.9以上
- Google Gemini API キー

## インストール

### 1. リポジトリのクローン

```bash
cd h:\python_workspace\tiktoktxtgen
```

### 2. 仮想環境の作成（推奨）

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. 依存ライブラリのインストール

```bash
pip install -r requirements.txt
```

### 4. 環境変数の設定

`.env.example`をコピーして`.env`を作成：

```bash
copy .env.example .env
```

`.env`ファイルを編集し、Google Gemini API キーを設定：

```
GEMINI_API_KEY=your_api_key_here
FLASK_ENV=development
FLASK_DEBUG=True
```

Google Gemini API キーの取得方法：
1. [Google AI Studio](https://makersuite.google.com/app/apikey)にアクセス
2. 「APIキーを作成」をクリック
3. 生成されたキーをコピーして`.env`に設定

## 使用方法

### 開発サーバーの起動

```bash
python app.py
```

アプリケーションが起動し、デフォルトで `http://localhost:5000` で利用可能になります。

### Web UIの操作

1. ブラウザで `http://localhost:5000` にアクセス
2. 「記事を入力」セクションにテキストをコピペ
3. **「分析を実行」ボタン**をクリック
4. 3つの分析結果が表示されます
5. 各結果の📋ボタンでコピー可能

## API仕様

### POST `/api/analyze`

記事テキストを分析するエンドポイント

**リクエスト例：**
```json
{
  "text": "記事本文...",
  "title": "記事タイトル（オプション）"
}
```

**レスポンス例（成功時）：**
```json
{
  "status": "success",
  "data": {
    "summary": "要約とインサイト",
    "discussion_points": ["論点1", "論点2", "論点3"],
    "social_post": "SNS投稿文（160-300字）",
    "character_count": 250
  }
}
```

**レスポンス例（エラー時）：**
```json
{
  "status": "error",
  "message": "エラーメッセージ"
}
```

### GET `/api/health`

API の健全性チェック

## プロジェクト構成

```
tiktoktxtgen/
├── SPECIFICATION.md          # 詳細仕様書
├── README.md                 # このファイル
├── requirements.txt          # Python依存ライブラリ
├── .env.example              # 環境変数テンプレート
├── .gitignore                # Git除外ファイル
├── app.py                    # Flaskメインアプリケーション
├── config.py                 # 設定ファイル
├── api/
│   └── analyzer.py           # Gemini API統合モジュール
├── templates/
│   └── index.html            # メインページ
├── static/
│   ├── css/
│   │   └── style.css         # スタイルシート
│   └── js/
│       └── app.js            # フロントエンドロジック
└── tests/
    └── test_analyzer.py      # テストファイル
```

## テスト実行

```bash
python -m pytest tests/
```

または

```bash
python -m unittest tests.test_analyzer
```

## トラブルシューティング

### ImportError が発生する場合

```bash
pip install google-generativeai
```

### API キーが無効な場合

- `.env`ファイルのAPI キーが正しく設定されているか確認
- キーに余分なスペースが含まれていないか確認
- Google AI Studioで新しいキーを再生成

### Port 5000 が既に使用されている場合

`app.py` の最後の行を編集：

```python
app.run(host='0.0.0.0', port=5001, debug=True)
```

## パフォーマンス考慮事項

- レスポンスタイム：通常 3-5秒（Gemini API 呼び出し含む）
- 3つの分析は順序実行のため、並行化で高速化の可能性あり
- API レート制限に注意

## セキュリティ注意事項

⚠️ **重要**
- `API キーを`をリポジトリに**絶対にコミットしない**
- `.env`ファイルは`.gitignore`に含める
- 本番環境では`DEBUG=False`に設定
- リバースプロキシ配下での運用を推奨

## 今後の拡張予定

- [ ] 複数言語対応
- [ ] 出力形式のカスタマイズ（ハッシュタグ追加オプションなど）
- [ ] 分析履歴の保存機能
- [ ] バッチ処理（複数テキストの一度分析）
- [ ] API レート制限の実装
- [ ] ダークモード対応

## ライセンス

MITライセンス

## 注意事項

- このツールは記事の自動分析を行うもので、生成内容の正確性を完全に保証しません
- SNS投稿前に、必ず生成内容を確認してください
- Google Gemini APIは有料サービスです（トークンベース課金）

## サポート

問題が発生した場合は、以下を確認してください：

1. `.env`ファイルが正しく設定されているか
2. Google Gemini API キーが有効か
3. Python とすべての依存ライブラリが正しくインストールされているか
4. ファイアウォール設定でポート 5000 が開いているか

## 開発者向け情報

### コード構成

- **app.py**: Flask アプリケーション、ルーティング、エラーハンドリング
- **api/analyzer.py**: Gemini API ラッパー、プロンプト設計、分析ロジック
- **templates/index.html**: HTML テンプレート
- **static/css/style.css**: CSS スタイル
- **static/js/app.js**: フロントエンド JavaScript

### 主要な関数

#### GeminiAnalyzer クラス

```python
analyzer = GeminiAnalyzer(api_key, config)
result = analyzer.analyze(text, title)
```

詳細は `SPECIFICATION.md` を参照してください。
