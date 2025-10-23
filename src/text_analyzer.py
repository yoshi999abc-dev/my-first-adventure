"""
Text Analyzer Module
抽出されたテキストを解析し、構造化された情報を抽出する
"""

import re
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextAnalyzer:
    """
    テキストから特定の情報を抽出・解析するクラス
    """

    def __init__(self):
        """初期化"""
        # 正規表現パターンの定義
        self.patterns = {
            # 日付パターン (例: 2024年1月1日, 2024/01/01, 2024-01-01)
            'date': [
                r'(\d{4})年(\d{1,2})月(\d{1,2})日',
                r'(\d{4})[/\-](\d{1,2})[/\-](\d{1,2})',
                r'(\d{1,2})[/\-](\d{1,2})[/\-](\d{4})',
            ],
            # 電話番号パターン
            'phone': [
                r'0\d{1,4}-\d{1,4}-\d{4}',
                r'0\d{9,10}',
            ],
            # 郵便番号パターン
            'postal_code': [
                r'〒?\s*(\d{3})-(\d{4})',
                r'\d{7}',
            ],
            # メールアドレスパターン
            'email': [
                r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            ],
            # 金額パターン
            'amount': [
                r'¥\s*[\d,]+',
                r'[\d,]+円',
                r'金額[:\s]*[\d,]+',
            ],
            # 番号パターン (注文番号、顧客番号など)
            'number': [
                r'(?:注文|顧客|会員|契約)番号[:\s]*([A-Z0-9\-]+)',
            ],
        }

    def extract_all_info(self, text: str) -> Dict[str, Any]:
        """
        テキストからすべての情報を抽出する

        Args:
            text: 解析するテキスト

        Returns:
            抽出された情報の辞書
        """
        logger.info("テキスト解析を開始")

        result = {
            'dates': self.extract_dates(text),
            'phones': self.extract_phones(text),
            'postal_codes': self.extract_postal_codes(text),
            'emails': self.extract_emails(text),
            'amounts': self.extract_amounts(text),
            'numbers': self.extract_numbers(text),
            'names': self.extract_names(text),
            'addresses': self.extract_addresses(text),
        }

        logger.info(f"解析完了: {sum(len(v) if isinstance(v, list) else 1 if v else 0 for v in result.values())}個の項目を抽出")
        return result

    def extract_dates(self, text: str) -> List[str]:
        """日付を抽出"""
        dates = []
        for pattern in self.patterns['date']:
            matches = re.finditer(pattern, text)
            for match in matches:
                dates.append(match.group(0))
        return list(set(dates))  # 重複を削除

    def extract_phones(self, text: str) -> List[str]:
        """電話番号を抽出"""
        phones = []
        for pattern in self.patterns['phone']:
            matches = re.finditer(pattern, text)
            for match in matches:
                phones.append(match.group(0))
        return list(set(phones))

    def extract_postal_codes(self, text: str) -> List[str]:
        """郵便番号を抽出"""
        postal_codes = []
        for pattern in self.patterns['postal_code']:
            matches = re.finditer(pattern, text)
            for match in matches:
                postal_codes.append(match.group(0))
        return list(set(postal_codes))

    def extract_emails(self, text: str) -> List[str]:
        """メールアドレスを抽出"""
        emails = []
        for pattern in self.patterns['email']:
            matches = re.finditer(pattern, text)
            for match in matches:
                emails.append(match.group(0))
        return list(set(emails))

    def extract_amounts(self, text: str) -> List[str]:
        """金額を抽出"""
        amounts = []
        for pattern in self.patterns['amount']:
            matches = re.finditer(pattern, text)
            for match in matches:
                amounts.append(match.group(0))
        return list(set(amounts))

    def extract_numbers(self, text: str) -> Dict[str, str]:
        """各種番号を抽出"""
        numbers = {}
        for pattern in self.patterns['number']:
            matches = re.finditer(pattern, text)
            for match in matches:
                key = match.group(0).split('番号')[0]
                value = match.group(1) if len(match.groups()) > 0 else match.group(0)
                numbers[key] = value
        return numbers

    def extract_names(self, text: str) -> List[str]:
        """
        名前を抽出する（基本的なパターンマッチング）

        Args:
            text: 解析するテキスト

        Returns:
            抽出された名前のリスト
        """
        names = []

        # 「氏名」「お名前」などのラベルの後の文字列を抽出
        name_patterns = [
            r'(?:氏名|名前|お名前)[:\s　]*([ぁ-ん一-龥々ァ-ヶー\s]{2,20})',
            r'(?:様|殿)\s*$',  # 敬称の前
        ]

        for pattern in name_patterns:
            matches = re.finditer(pattern, text, re.MULTILINE)
            for match in matches:
                if len(match.groups()) > 0:
                    name = match.group(1).strip()
                    if name:
                        names.append(name)

        return list(set(names))

    def extract_addresses(self, text: str) -> List[str]:
        """
        住所を抽出する

        Args:
            text: 解析するテキスト

        Returns:
            抽出された住所のリスト
        """
        addresses = []

        # 都道府県から始まる住所パターン
        prefecture_pattern = r'((?:北海道|東京都|京都府|大阪府|.{2,3}県)[^\n]{5,50})'
        matches = re.finditer(prefecture_pattern, text)

        for match in matches:
            address = match.group(1).strip()
            addresses.append(address)

        return list(set(addresses))

    def extract_field_value(self, text: str, field_name: str) -> Optional[str]:
        """
        特定のフィールド名に対応する値を抽出する

        Args:
            text: 解析するテキスト
            field_name: フィールド名

        Returns:
            抽出された値、見つからない場合はNone
        """
        # フィールド名の後に続く値を抽出
        pattern = rf'{re.escape(field_name)}[:\s　]*([^\n]+)'
        match = re.search(pattern, text)

        if match:
            value = match.group(1).strip()
            return value if value else None

        return None

    def create_structured_data(self, text: str, field_mapping: Dict[str, str]) -> Dict[str, Any]:
        """
        フィールドマッピングに基づいて構造化データを作成する

        Args:
            text: 解析するテキスト
            field_mapping: フィールド名のマッピング (表示名 -> データキー)

        Returns:
            構造化されたデータ
        """
        logger.info("構造化データを作成中")

        structured_data = {}

        for display_name, data_key in field_mapping.items():
            value = self.extract_field_value(text, display_name)
            if value:
                structured_data[data_key] = value

        # 自動抽出データも追加
        auto_extracted = self.extract_all_info(text)

        # 抽出したデータがある場合は追加
        if auto_extracted['dates']:
            structured_data.setdefault('date', auto_extracted['dates'][0])
        if auto_extracted['emails']:
            structured_data.setdefault('email', auto_extracted['emails'][0])
        if auto_extracted['phones']:
            structured_data.setdefault('phone', auto_extracted['phones'][0])

        logger.info(f"構造化データ作成完了: {len(structured_data)}個のフィールド")
        return structured_data
