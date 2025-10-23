# 書類スキャンシステム (Document Scan System)

スキャンした書類から情報を自動的に取得して、フォームの各項目に適切に入力するPythonシステムです。

## 概要

このシステムは、OCR（光学文字認識）技術を使用して、スキャンした書類や画像から情報を抽出し、定義されたフォームフィールドに自動的に入力します。

### 主な機能

- **画像前処理**: ノイズ除去、二値化などでOCR精度を向上
- **OCRテキスト抽出**: Tesseract OCRを使用した日本語・英語テキストの抽出
- **情報解析**: 日付、電話番号、メールアドレス、住所などの自動検出
- **フォーム自動入力**: 抽出した情報をフォームフィールドに自動マッピング
- **位置情報抽出**: テキストの位置座標と信頼度の取得
- **データエクスポート**: JSON形式でのフォームデータ出力

## 必要要件

### システム要件

- Python 3.8以上
- Tesseract OCR

### Tesseract OCRのインストール

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
sudo apt-get install tesseract-ocr-jpn  # 日本語サポート
```

#### macOS
```bash
brew install tesseract
brew install tesseract-lang  # 日本語サポート
```

#### Windows
[Tesseract OCR for Windows](https://github.com/UB-Mannheim/tesseract/wiki)からインストーラーをダウンロードしてインストール

## インストール

1. リポジトリをクローン
```bash
git clone <repository-url>
cd my-first-adventure
```

2. 依存パッケージをインストール
```bash
pip install -r requirements.txt
```

## 使用方法

### 基本的な使用例

```python
from src.document_scanner import DocumentScanner
from src.text_analyzer import TextAnalyzer
from src.form_filler import FormFiller

# 1. ドキュメントスキャナーを初期化
scanner = DocumentScanner(lang='jpn+eng')

# 2. 画像からテキストを抽出
text = scanner.extract_text('document.jpg', preprocess=True)

# 3. テキストから情報を抽出
analyzer = TextAnalyzer()
extracted_info = analyzer.extract_all_info(text)

# 4. フォームを定義
filler = FormFiller()
form_fields = [
    {'name': '氏名', 'type': 'text', 'required': True},
    {'name': '電話番号', 'type': 'tel', 'required': True},
    {'name': 'メールアドレス', 'type': 'email'},
]
form = filler.create_form('申込フォーム', form_fields)

# 5. フォームに自動入力
filled_form = filler.auto_fill_form('申込フォーム', extracted_info)

# 6. 結果を確認
summary = filler.get_form_summary('申込フォーム')
print(f"入力率: {summary['completion_rate']}")
```

### サンプルコードの実行

#### 基本的な使用例（テキストベース）
```bash
python examples/basic_usage.py
```

#### 画像スキャン例
```bash
python examples/image_scan_example.py path/to/your/document.jpg
```

## プロジェクト構造

```
my-first-adventure/
├── src/                          # ソースコード
│   ├── __init__.py
│   ├── document_scanner.py       # OCR・画像処理モジュール
│   ├── text_analyzer.py          # テキスト解析モジュール
│   └── form_filler.py            # フォーム入力モジュール
├── examples/                     # 使用例
│   ├── basic_usage.py            # 基本的な使用例
│   └── image_scan_example.py     # 画像スキャン例
├── tests/                        # テストファイル
├── requirements.txt              # Python依存関係
└── README.md                     # このファイル
```

## 主要モジュール

### DocumentScanner

画像処理とOCR機能を提供します。

**主要メソッド:**
- `extract_text(image_path, preprocess=True)`: 画像からテキストを抽出
- `extract_text_with_boxes(image_path)`: テキストと位置情報を抽出
- `preprocess_image(image_path)`: 画像の前処理
- `detect_document_region(image_path)`: 書類領域の検出

### TextAnalyzer

抽出されたテキストから構造化された情報を抽出します。

**主要メソッド:**
- `extract_all_info(text)`: すべての情報を自動抽出
- `extract_dates(text)`: 日付を抽出
- `extract_phones(text)`: 電話番号を抽出
- `extract_emails(text)`: メールアドレスを抽出
- `extract_addresses(text)`: 住所を抽出
- `create_structured_data(text, field_mapping)`: 構造化データを作成

### FormFiller

抽出された情報をフォームフィールドに自動入力します。

**主要メソッド:**
- `create_form(form_name, field_definitions)`: フォームを作成
- `fill_form(form_name, extracted_data, field_mapping)`: フォームに入力
- `auto_fill_form(form_name, extracted_data)`: 自動入力
- `get_form_summary(form_name)`: フォームサマリーを取得
- `export_form_data(form_name, output_path, format='json')`: データをエクスポート

## 抽出可能な情報

- 日付（YYYY年MM月DD日、YYYY/MM/DD、YYYY-MM-DD形式）
- 電話番号（0XX-XXXX-XXXX、0XXXXXXXXXX形式）
- 郵便番号（XXX-XXXX、XXXXXXX形式）
- メールアドレス
- 金額（¥XXX、XXX円形式）
- 各種番号（注文番号、顧客番号など）
- 名前
- 住所

## カスタマイズ

### カスタムフィールドの追加

```python
# カスタムフィールド定義
custom_fields = [
    {
        'name': '会員番号',
        'type': 'text',
        'required': True,
        'validation_pattern': r'^[A-Z]{3}\d{6}$'
    },
    # ... その他のフィールド
]

form = filler.create_form('カスタムフォーム', custom_fields)
```

### カスタム抽出パターンの追加

`TextAnalyzer`クラスの`patterns`辞書にカスタムパターンを追加できます。

```python
analyzer = TextAnalyzer()
analyzer.patterns['custom_id'] = [r'ID:\s*([A-Z0-9]+)']
```

## トラブルシューティング

### Tesseract OCRが見つからないエラー

Tesseract OCRがシステムにインストールされているか確認してください。

### 日本語テキストが抽出できない

日本語言語データ（tesseract-ocr-jpn）がインストールされているか確認してください。

### OCR精度が低い

- 画像の品質を向上させる
- `preprocess=True`を使用して前処理を有効にする
- 画像の解像度を上げる（最低300dpi推奨）

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。

## 貢献

プルリクエストを歓迎します。大きな変更の場合は、まずissueを開いて変更内容を議論してください。

## サポート

問題や質問がある場合は、GitHubのissueを作成してください。