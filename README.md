# eBay Scraping & Data Management System

## プロジェクト概要

このシステムは、eBay販売のための包括的なデータ分析・管理ツールです。Terapeakからのデータ取得、キーワード重複検出、価格分析、出品データ生成まで一貫して処理できます。

## 主要機能

### 1. Terapeak スクレイピング
- キーワード検索による販売データ取得
- AvgSoldPrice, AvgShipping, TotalSold, ItemSold, Date, Last Sold の抽出
- バッチ処理による大量データ取得

### 2. キーワード重複検出・分析
- タイトルベースの重複キーワード抽出
- ファジーマッチングによる類似キーワード検出
- パフォーマンス分析と競合調査

### 3. eBay価格分析
- 商品コンディション別最安値取得
- カテゴリ番号自動判定
- 競合価格分析

### 4. 出品データ生成
- eBay FileExchange対応CSV生成
- 画像自動ダウンロード
- Haru在庫管理データ作成

## セットアップ

### 必要な環境
- Python 3.8+
- Chrome Browser
- ChromeDriver

### インストール

```bash
# 依存関係のインストール
pip install -r requirements.txt

# ChromeDriverのセットアップ
# Windows: https://chromedriver.chromium.org/downloads
# macOS: brew install chromedriver
# Linux: apt-get install chromium-chromedriver
```

### 設定ファイル

`config/settings.yaml` を作成:

```yaml
terapeak:
  username: "your_username"
  password: "your_password"
  timeout: 30
  headless: true

ebay:
  base_url: "https://www.ebay.com"
  search_delay: 2
  max_retries: 3

google_sheets:
  spreadsheet_id: "your_spreadsheet_id"
  credentials_file: "path/to/credentials.json"

export:
  output_dir: "data/exports"
  image_dir: "data/images"
```

## 使用方法

### 基本的な実行

```bash
python main.py
```

### 個別モジュールの使用

```python
from src.scrapers.terapeak_scraper import TerapeakScraper
from src.processors.keyword_processor import KeywordProcessor

# Terapeakスクレイピング
scraper = TerapeakScraper()
scraper.setup_driver()
scraper.login(username, password)

# キーワード検索
results = scraper.search_keyword("example keyword")

# キーワード処理
processor = KeywordProcessor()
duplicates = processor.find_duplicate_keywords(data)
```

## 実装のポイント

### 1. エラーハンドリング
- ネットワークタイムアウト対策
- レート制限対応
- データ検証機能

### 2. パフォーマンス最適化
- 並行処理による高速化
- キャッシュ機能
- メモリ効率化

### 3. 拡張性
- モジュラー設計
- 設定ファイルによる柔軟性
- プラグイン対応

## 開発ガイドライン

### コード品質
- PEP 8準拠
- 型ヒント使用
- ドキュメント文字列記述

### テスト
```bash
pytest tests/
```

### ログ出力
- 詳細なログ記録
- エラー追跡
- パフォーマンス監視

## トラブルシューティング

### よくある問題

1. **ChromeDriverエラー**
   - ChromeDriverのバージョン確認
   - PATH設定の確認

2. **ログイン失敗**
   - 認証情報の確認
   - ネットワーク接続確認

3. **データ取得エラー**
   - セレクタの更新
   - レート制限の確認

## 今後の拡張予定

- GUIインターフェース
- クラウド実行対応
- リアルタイム監視
- 機械学習による価格予測

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。
