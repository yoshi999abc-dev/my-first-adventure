"""
基本的な使用例
スキャンした書類から情報を抽出してフォームに入力する
"""

import sys
import os

# srcディレクトリをパスに追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from document_scanner import DocumentScanner
from text_analyzer import TextAnalyzer
from form_filler import FormFiller


def main():
    """基本的な使用例のデモ"""

    print("=" * 60)
    print("書類スキャンシステム - 基本使用例")
    print("=" * 60)

    # 1. ドキュメントスキャナーの初期化
    print("\n[1] ドキュメントスキャナーを初期化...")
    scanner = DocumentScanner(lang='jpn+eng')

    # 2. テキストアナライザーの初期化
    print("[2] テキストアナライザーを初期化...")
    analyzer = TextAnalyzer()

    # 3. フォームフィラーの初期化
    print("[3] フォームフィラーを初期化...")
    filler = FormFiller()

    # 4. サンプルテキスト（実際の使用では、scanner.extract_text()で画像から抽出）
    print("\n[4] サンプルテキストで動作確認...")
    sample_text = """
    お申込書

    氏名: 山田 太郎
    電話番号: 03-1234-5678
    メールアドレス: yamada@example.com
    郵便番号: 123-4567
    住所: 東京都渋谷区渋谷1-2-3
    生年月日: 1990年5月15日

    注文番号: ORD-2024-001
    金額: ¥50,000
    """

    print("\n--- サンプルテキスト ---")
    print(sample_text)

    # 5. テキストから情報を抽出
    print("\n[5] テキストから情報を抽出...")
    extracted_info = analyzer.extract_all_info(sample_text)

    print("\n--- 抽出された情報 ---")
    for key, value in extracted_info.items():
        if value:
            print(f"{key}: {value}")

    # 6. フォームを定義
    print("\n[6] フォームを定義...")
    form_fields = [
        {'name': '氏名', 'type': 'text', 'required': True},
        {'name': '電話番号', 'type': 'tel', 'required': True},
        {'name': 'メールアドレス', 'type': 'email', 'required': True},
        {'name': '郵便番号', 'type': 'text'},
        {'name': '住所', 'type': 'text', 'required': True},
        {'name': '生年月日', 'type': 'date'},
    ]

    form = filler.create_form('申込フォーム', form_fields)

    # 7. フォームに自動入力
    print("\n[7] フォームに自動入力...")

    # 構造化データを作成
    field_mapping = {
        '氏名': 'name',
        '電話番号': 'phone',
        'メールアドレス': 'email',
        '郵便番号': 'postal_code',
        '住所': 'address',
        '生年月日': 'birth_date',
    }

    structured_data = analyzer.create_structured_data(sample_text, field_mapping)

    # データをフォームに入力
    filled_form = filler.fill_form('申込フォーム', structured_data,
                                   {v: k for k, v in field_mapping.items()})

    # 8. フォームの内容を確認
    print("\n--- 入力されたフォーム ---")
    if filled_form:
        for field_name, field in filled_form.fields.items():
            status = "✓" if field.value else "✗"
            required = "(必須)" if field.required else ""
            print(f"{status} {field_name} {required}: {field.value or '(未入力)'}")

    # 9. フォームのサマリーを表示
    print("\n[8] フォームサマリー...")
    summary = filler.get_form_summary('申込フォーム')
    if summary:
        print(f"\nフォーム名: {summary['name']}")
        print(f"総フィールド数: {summary['total_fields']}")
        print(f"入力済み: {summary['filled_fields']}")
        print(f"必須フィールド: {summary['required_filled']}/{summary['required_fields']}")
        print(f"入力率: {summary['completion_rate']}")
        print(f"バリデーション: {'✓ 合格' if summary['is_valid'] else '✗ 不合格'}")

    # 10. フォームデータをエクスポート
    print("\n[9] フォームデータをエクスポート...")
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'form_data.json')

    if filler.export_form_data('申込フォーム', output_path):
        print(f"エクスポート完了: {output_path}")

    print("\n" + "=" * 60)
    print("デモ完了!")
    print("=" * 60)


if __name__ == '__main__':
    main()
