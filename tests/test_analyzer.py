"""
テストスイート - analyzer.py のテスト
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
from api.analyzer import GeminiAnalyzer


class TestGeminiAnalyzer(unittest.TestCase):
    """GeminiAnalyzer クラスのテスト"""

    def setUp(self):
        """テスト前の初期化"""
        # モック API キー
        self.api_key = "test_api_key_12345"

    @patch("api.analyzer.genai.configure")
    @patch("api.analyzer.genai.GenerativeModel")
    def test_analyzer_initialization(self, mock_model, mock_configure):
        """Analyzer の初期化テスト"""
        analyzer = GeminiAnalyzer(self.api_key)

        mock_configure.assert_called_once_with(api_key=self.api_key)
        self.assertIsNotNone(analyzer.model)

    @patch("api.analyzer.genai.configure")
    @patch("api.analyzer.genai.GenerativeModel")
    def test_analyze_empty_text(self, mock_model, mock_configure):
        """空のテキスト入力時のテスト"""
        analyzer = GeminiAnalyzer(self.api_key)

        with self.assertRaises(ValueError):
            analyzer.analyze("")

        with self.assertRaises(ValueError):
            analyzer.analyze("   ")

    @patch("api.analyzer.genai.configure")
    @patch("api.analyzer.genai.GenerativeModel")
    def test_analyze_valid_text(self, mock_model, mock_configure):
        """有効なテキスト入力時のテスト"""
        # モック設定
        mock_instance = MagicMock()
        mock_model.return_value = mock_instance

        # モックレスポンス設定
        mock_response = MagicMock()
        mock_response.text = "テスト要約"
        mock_instance.generate_content.return_value = mock_response

        analyzer = GeminiAnalyzer(self.api_key)
        analyzer.model = mock_instance

        # テスト実行
        test_text = "これはテスト記事です。" * 10
        result = analyzer.analyze(test_text)

        # 結果の確認
        self.assertIn("summary", result)
        self.assertIn("discussion_points", result)
        self.assertIn("social_post", result)
        self.assertIn("character_count", result)

    def test_build_summary_prompt(self):
        """サマリープロンプト構築テスト"""
        test_text = "テスト記事"
        test_title = "テストタイトル"

        prompt = GeminiAnalyzer._build_summary_prompt(test_text, test_title)

        self.assertIn(test_text, prompt)
        self.assertIn(test_title, prompt)
        self.assertIn("要約とインサイト", prompt)

    def test_build_discussion_prompt(self):
        """論点抽出プロンプト構築テスト"""
        test_text = "テスト記事"

        prompt = GeminiAnalyzer._build_discussion_prompt(test_text)

        self.assertIn(test_text, prompt)
        self.assertIn("論点", prompt)

    def test_build_social_prompt(self):
        """SNS投稿プロンプト構築テスト"""
        test_text = "テスト記事"
        test_summary = "テスト要約"
        test_points = ["論点1", "論点2"]

        prompt = GeminiAnalyzer._build_social_prompt(
            test_text, test_summary, test_points
        )

        self.assertIn(test_text, prompt)
        self.assertIn(test_summary, prompt)
        self.assertIn("160-300", prompt)


class TestPromptValidation(unittest.TestCase):
    """プロンプトバリデーションテスト"""

    def test_summary_prompt_includes_key_phrases(self):
        """サマリープロンプトに必要なキーフレーズが含まれているか"""
        text = "テスト"
        prompt = GeminiAnalyzer._build_summary_prompt(text)

        required_phrases = ["記事", "要約", "インサイト"]
        for phrase in required_phrases:
            self.assertIn(phrase, prompt)

    def test_discussion_prompt_includes_key_phrases(self):
        """論点抽出プロンプトに必要なキーフレーズが含まれているか"""
        text = "テスト"
        prompt = GeminiAnalyzer._build_discussion_prompt(text)

        required_phrases = ["論点", "SNS", "議論"]
        for phrase in required_phrases:
            self.assertIn(phrase, prompt)

    def test_social_prompt_includes_key_phrases(self):
        """SNS投稿プロンプトに必要なキーフレーズが含まれているか"""
        text = "テスト"
        summary = "要約"
        points = ["点"]
        prompt = GeminiAnalyzer._build_social_prompt(text, summary, points)

        required_phrases = ["160-300", "フック", "ハッシュタグ"]
        for phrase in required_phrases:
            self.assertIn(phrase, prompt)


if __name__ == "__main__":
    unittest.main()
