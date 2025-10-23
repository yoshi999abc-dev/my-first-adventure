"""
Form Filler Module
抽出された情報をフォームフィールドに自動入力する
"""

from typing import Dict, List, Any, Optional
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FormField:
    """フォームフィールドを表すクラス"""

    def __init__(self, name: str, field_type: str, required: bool = False,
                 validation_pattern: Optional[str] = None):
        """
        フォームフィールドの初期化

        Args:
            name: フィールド名
            field_type: フィールドタイプ (text, email, tel, date, number など)
            required: 必須フィールドかどうか
            validation_pattern: バリデーション用の正規表現パターン
        """
        self.name = name
        self.field_type = field_type
        self.required = required
        self.validation_pattern = validation_pattern
        self.value = None

    def set_value(self, value: Any) -> bool:
        """
        フィールドに値を設定する

        Args:
            value: 設定する値

        Returns:
            設定が成功したかどうか
        """
        if value is None and self.required:
            logger.warning(f"必須フィールド '{self.name}' に値が設定されていません")
            return False

        self.value = value
        return True

    def is_valid(self) -> bool:
        """フィールドの値が有効かどうかを検証"""
        if self.required and not self.value:
            return False
        return True

    def to_dict(self) -> Dict[str, Any]:
        """フィールド情報を辞書形式で返す"""
        return {
            'name': self.name,
            'type': self.field_type,
            'required': self.required,
            'value': self.value
        }


class Form:
    """フォームを表すクラス"""

    def __init__(self, name: str):
        """
        フォームの初期化

        Args:
            name: フォーム名
        """
        self.name = name
        self.fields: Dict[str, FormField] = {}

    def add_field(self, field: FormField) -> None:
        """フォームにフィールドを追加"""
        self.fields[field.name] = field
        logger.debug(f"フィールド '{field.name}' を追加")

    def get_field(self, name: str) -> Optional[FormField]:
        """フィールドを取得"""
        return self.fields.get(name)

    def set_field_value(self, name: str, value: Any) -> bool:
        """フィールドに値を設定"""
        field = self.get_field(name)
        if field:
            return field.set_value(value)
        logger.warning(f"フィールド '{name}' が見つかりません")
        return False

    def validate(self) -> bool:
        """フォーム全体を検証"""
        is_valid = True
        for field in self.fields.values():
            if not field.is_valid():
                logger.error(f"フィールド '{field.name}' のバリデーションエラー")
                is_valid = False
        return is_valid

    def to_dict(self) -> Dict[str, Any]:
        """フォーム情報を辞書形式で返す"""
        return {
            'name': self.name,
            'fields': {name: field.to_dict() for name, field in self.fields.items()}
        }

    def get_filled_data(self) -> Dict[str, Any]:
        """入力されたデータのみを取得"""
        return {
            name: field.value
            for name, field in self.fields.items()
            if field.value is not None
        }


class FormFiller:
    """
    抽出されたデータをフォームに自動入力するクラス
    """

    def __init__(self):
        """初期化"""
        self.forms: Dict[str, Form] = {}

    def create_form(self, form_name: str, field_definitions: List[Dict[str, Any]]) -> Form:
        """
        フォームを作成する

        Args:
            form_name: フォーム名
            field_definitions: フィールド定義のリスト

        Returns:
            作成されたフォーム
        """
        logger.info(f"フォーム '{form_name}' を作成中")

        form = Form(form_name)

        for field_def in field_definitions:
            field = FormField(
                name=field_def['name'],
                field_type=field_def.get('type', 'text'),
                required=field_def.get('required', False),
                validation_pattern=field_def.get('validation_pattern')
            )
            form.add_field(field)

        self.forms[form_name] = form
        logger.info(f"フォーム '{form_name}' 作成完了: {len(form.fields)}個のフィールド")

        return form

    def fill_form(self, form_name: str, extracted_data: Dict[str, Any],
                  field_mapping: Optional[Dict[str, str]] = None) -> Optional[Form]:
        """
        抽出されたデータでフォームを埋める

        Args:
            form_name: フォーム名
            extracted_data: 抽出されたデータ
            field_mapping: データキーとフィールド名のマッピング

        Returns:
            入力されたフォーム、フォームが見つからない場合はNone
        """
        form = self.forms.get(form_name)
        if not form:
            logger.error(f"フォーム '{form_name}' が見つかりません")
            return None

        logger.info(f"フォーム '{form_name}' にデータを入力中")

        # フィールドマッピングが指定されている場合は使用
        if field_mapping:
            for data_key, field_name in field_mapping.items():
                if data_key in extracted_data:
                    form.set_field_value(field_name, extracted_data[data_key])
        else:
            # マッピングがない場合は、同じ名前のフィールドに自動的に割り当て
            for key, value in extracted_data.items():
                form.set_field_value(key, value)

        # 入力されたフィールド数をログ出力
        filled_count = sum(1 for field in form.fields.values() if field.value is not None)
        logger.info(f"入力完了: {filled_count}/{len(form.fields)}個のフィールド")

        return form

    def auto_fill_form(self, form_name: str, extracted_data: Dict[str, Any]) -> Optional[Form]:
        """
        抽出されたデータの型に基づいて自動的にフォームを埋める

        Args:
            form_name: フォーム名
            extracted_data: 抽出されたデータ

        Returns:
            入力されたフォーム、フォームが見つからない場合はNone
        """
        form = self.forms.get(form_name)
        if not form:
            logger.error(f"フォーム '{form_name}' が見つかりません")
            return None

        logger.info(f"フォーム '{form_name}' に自動入力中")

        for field in form.fields.values():
            # フィールドタイプに応じてデータを割り当て
            if field.field_type == 'email' and 'emails' in extracted_data:
                emails = extracted_data['emails']
                if emails and isinstance(emails, list) and len(emails) > 0:
                    field.set_value(emails[0])

            elif field.field_type == 'tel' and 'phones' in extracted_data:
                phones = extracted_data['phones']
                if phones and isinstance(phones, list) and len(phones) > 0:
                    field.set_value(phones[0])

            elif field.field_type == 'date' and 'dates' in extracted_data:
                dates = extracted_data['dates']
                if dates and isinstance(dates, list) and len(dates) > 0:
                    field.set_value(dates[0])

            elif field.field_type == 'text':
                # テキストフィールドは名前に基づいて割り当て
                if '住所' in field.name and 'addresses' in extracted_data:
                    addresses = extracted_data['addresses']
                    if addresses and isinstance(addresses, list) and len(addresses) > 0:
                        field.set_value(addresses[0])

                elif '名前' in field.name or '氏名' in field.name:
                    if 'names' in extracted_data:
                        names = extracted_data['names']
                        if names and isinstance(names, list) and len(names) > 0:
                            field.set_value(names[0])

        filled_count = sum(1 for field in form.fields.values() if field.value is not None)
        logger.info(f"自動入力完了: {filled_count}/{len(form.fields)}個のフィールド")

        return form

    def export_form_data(self, form_name: str, output_path: str,
                         format: str = 'json') -> bool:
        """
        フォームデータをエクスポートする

        Args:
            form_name: フォーム名
            output_path: 出力ファイルパス
            format: 出力形式 (json, csv など)

        Returns:
            エクスポートが成功したかどうか
        """
        form = self.forms.get(form_name)
        if not form:
            logger.error(f"フォーム '{form_name}' が見つかりません")
            return False

        try:
            if format == 'json':
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(form.to_dict(), f, ensure_ascii=False, indent=2)
                logger.info(f"フォームデータをエクスポート: {output_path}")
                return True
            else:
                logger.error(f"サポートされていない形式: {format}")
                return False

        except Exception as e:
            logger.error(f"エクスポートエラー: {e}")
            return False

    def get_form_summary(self, form_name: str) -> Optional[Dict[str, Any]]:
        """
        フォームのサマリーを取得

        Args:
            form_name: フォーム名

        Returns:
            フォームサマリー
        """
        form = self.forms.get(form_name)
        if not form:
            return None

        filled_count = sum(1 for field in form.fields.values() if field.value is not None)
        required_count = sum(1 for field in form.fields.values() if field.required)
        required_filled = sum(
            1 for field in form.fields.values()
            if field.required and field.value is not None
        )

        return {
            'name': form.name,
            'total_fields': len(form.fields),
            'filled_fields': filled_count,
            'required_fields': required_count,
            'required_filled': required_filled,
            'is_valid': form.validate(),
            'completion_rate': f"{(filled_count / len(form.fields) * 100):.1f}%" if form.fields else "0%"
        }
