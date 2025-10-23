"""
Document Scanner Module
スキャンした書類から情報を抽出するためのOCR機能を提供
"""

import cv2
import numpy as np
from PIL import Image
import pytesseract
from typing import Dict, List, Optional, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentScanner:
    """
    書類スキャンとOCR処理を行うクラス
    """

    def __init__(self, lang: str = 'jpn+eng'):
        """
        初期化

        Args:
            lang: Tesseract OCRで使用する言語 (デフォルト: 日本語+英語)
        """
        self.lang = lang

    def preprocess_image(self, image_path: str) -> np.ndarray:
        """
        画像の前処理を行い、OCRの精度を向上させる

        Args:
            image_path: 処理する画像のパス

        Returns:
            前処理された画像データ
        """
        logger.info(f"画像を前処理中: {image_path}")

        # 画像を読み込む
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"画像が読み込めません: {image_path}")

        # グレースケールに変換
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # ノイズ除去
        denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)

        # 適応的二値化で文字を際立たせる
        binary = cv2.adaptiveThreshold(
            denoised,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            11,
            2
        )

        # モルフォロジー変換でノイズをさらに除去
        kernel = np.ones((1, 1), np.uint8)
        processed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

        return processed

    def extract_text(self, image_path: str, preprocess: bool = True) -> str:
        """
        画像からテキストを抽出する

        Args:
            image_path: 画像のパス
            preprocess: 前処理を行うかどうか

        Returns:
            抽出されたテキスト
        """
        logger.info(f"テキストを抽出中: {image_path}")

        try:
            if preprocess:
                # 前処理を実行
                processed_img = self.preprocess_image(image_path)
                # NumPy配列からPIL Imageに変換
                pil_img = Image.fromarray(processed_img)
            else:
                # 直接画像を読み込む
                pil_img = Image.open(image_path)

            # OCR実行
            custom_config = r'--oem 3 --psm 6'
            text = pytesseract.image_to_string(
                pil_img,
                lang=self.lang,
                config=custom_config
            )

            logger.info(f"テキスト抽出完了: {len(text)}文字")
            return text.strip()

        except Exception as e:
            logger.error(f"テキスト抽出エラー: {e}")
            raise

    def extract_text_with_boxes(self, image_path: str) -> List[Dict]:
        """
        画像からテキストと位置情報を抽出する

        Args:
            image_path: 画像のパス

        Returns:
            テキストと位置情報のリスト
        """
        logger.info(f"テキストと位置情報を抽出中: {image_path}")

        try:
            processed_img = self.preprocess_image(image_path)
            pil_img = Image.fromarray(processed_img)

            # OCRでテキストと位置情報を取得
            data = pytesseract.image_to_data(
                pil_img,
                lang=self.lang,
                output_type=pytesseract.Output.DICT
            )

            # 結果を整形
            results = []
            n_boxes = len(data['text'])

            for i in range(n_boxes):
                text = data['text'][i].strip()
                if text:  # 空でないテキストのみ
                    results.append({
                        'text': text,
                        'confidence': float(data['conf'][i]),
                        'x': data['left'][i],
                        'y': data['top'][i],
                        'width': data['width'][i],
                        'height': data['height'][i]
                    })

            logger.info(f"抽出完了: {len(results)}個のテキストボックス")
            return results

        except Exception as e:
            logger.error(f"テキスト・位置情報抽出エラー: {e}")
            raise

    def detect_document_region(self, image_path: str) -> Optional[Tuple[int, int, int, int]]:
        """
        画像から書類の領域を検出する

        Args:
            image_path: 画像のパス

        Returns:
            書類領域の座標 (x, y, width, height) または None
        """
        logger.info(f"書類領域を検出中: {image_path}")

        try:
            img = cv2.imread(image_path)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # エッジ検出
            edges = cv2.Canny(gray, 50, 150, apertureSize=3)

            # 輪郭検出
            contours, _ = cv2.findContours(
                edges,
                cv2.RETR_EXTERNAL,
                cv2.CHAIN_APPROX_SIMPLE
            )

            if not contours:
                return None

            # 最大の輪郭を見つける
            largest_contour = max(contours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(largest_contour)

            logger.info(f"書類領域検出: x={x}, y={y}, w={w}, h={h}")
            return (x, y, w, h)

        except Exception as e:
            logger.error(f"書類領域検出エラー: {e}")
            return None

    def save_preprocessed_image(self, image_path: str, output_path: str) -> None:
        """
        前処理済み画像を保存する

        Args:
            image_path: 入力画像のパス
            output_path: 出力画像のパス
        """
        processed = self.preprocess_image(image_path)
        cv2.imwrite(output_path, processed)
        logger.info(f"前処理済み画像を保存: {output_path}")
