"""
画像スキャン使用例
実際の画像ファイルからテキストを抽出してフォームに入力する
"""

import sys
import os

# srcディレクトリをパスに追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from document_scanner import DocumentScanner
from text_analyzer import TextAnalyzer
from form_filler import FormFiller


def scan_and_fill_form(image_path: str, form_name: str = 'スキャンフォーム'):
    """
    画像をスキャンしてフォームに入力する

    Args:
        image_path: スキャンする画像のパス
        form_name: フォーム名
    """
    if not os.path.exists(image_path):
        print(f"エラー: 画像ファイルが見つかりません: {image_path}")
        return

    print(f"画像をスキャン中: {image_path}\n")

    # 1. ドキュメントスキャナーでテキストを抽出
    scanner = DocumentScanner(lang='jpn+eng')

    print("テキストを抽出中...")
    text = scanner.extract_text(image_path, preprocess=True)

    print("\n--- 抽出されたテキスト ---")
    print(text)
    print("-" * 60)

    # 2. テキストを解析
    analyzer = TextAnalyzer()
    extracted_info = analyzer.extract_all_info(text)

    print("\n--- 抽出された情報 ---")
    for key, value in extracted_info.items():
        if value:
            print(f"{key}: {value}")

    # 3. 位置情報付きでテキストを抽出
    print("\n位置情報付きテキストを抽出中...")
    text_boxes = scanner.extract_text_with_boxes(image_path)

    print(f"\n抽出されたテキストボックス数: {len(text_boxes)}")
    print("\n信頼度が高いテキスト (90%以上):")
    high_confidence_boxes = [
        box for box in text_boxes
        if box['confidence'] > 90
    ]

    for box in high_confidence_boxes[:10]:  # 最初の10個のみ表示
        print(f"  - {box['text']} (信頼度: {box['confidence']:.1f}%)")

    # 4. フォームを作成して自動入力
    filler = FormFiller()

    form_fields = [
        {'name': '氏名', 'type': 'text', 'required': True},
        {'name': '電話番号', 'type': 'tel'},
        {'name': 'メールアドレス', 'type': 'email'},
        {'name': '郵便番号', 'type': 'text'},
        {'name': '住所', 'type': 'text'},
        {'name': '日付', 'type': 'date'},
    ]

    form = filler.create_form(form_name, form_fields)
    filled_form = filler.auto_fill_form(form_name, extracted_info)

    # 5. 結果を表示
    print("\n--- フォーム入力結果 ---")
    if filled_form:
        for field_name, field in filled_form.fields.items():
            status = "✓" if field.value else "✗"
            required = "(必須)" if field.required else ""
            print(f"{status} {field_name} {required}: {field.value or '(未入力)'}")

    # 6. サマリーを表示
    summary = filler.get_form_summary(form_name)
    if summary:
        print(f"\n入力率: {summary['completion_rate']}")
        print(f"バリデーション: {'合格' if summary['is_valid'] else '不合格'}")

    # 7. 前処理済み画像を保存（デバッグ用）
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)

    preprocessed_path = os.path.join(output_dir, 'preprocessed_image.png')
    scanner.save_preprocessed_image(image_path, preprocessed_path)
    print(f"\n前処理済み画像を保存: {preprocessed_path}")


def main():
    """メイン関数"""
    print("=" * 60)
    print("画像スキャン使用例")
    print("=" * 60)

    if len(sys.argv) > 1:
        # コマンドライン引数で画像パスが指定された場合
        image_path = sys.argv[1]
        scan_and_fill_form(image_path)
    else:
        print("\n使用方法:")
        print("  python image_scan_example.py <画像ファイルパス>")
        print("\n例:")
        print("  python image_scan_example.py /path/to/document.jpg")
        print("\nまたは、サンプル画像を用意してから実行してください。")


if __name__ == '__main__':
    main()
