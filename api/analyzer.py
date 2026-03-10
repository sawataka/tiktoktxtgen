"""
Google Gemini API統合モジュール
3つのタイプの分析を実行する

このモジュールは以下を提供します:
- `GeminiAnalyzer` クラス: 要約、論点抽出、SNS投稿文生成
- `validate_api_key` 関数: APIキーの簡易検証

注意: 実際のモデル名は環境により変わるため、利用可能なモデルを検出して使用します。
"""

import logging
from typing import Dict, List, Optional
import google.generativeai as genai

# ロガー設定
logger = logging.getLogger(__name__)


class GeminiAnalyzer:
    """Google Gemini APIを使用したテキスト分析クラス"""

    def __init__(self, api_key: str, config: Optional[Dict] = None):
        """
        初期化処理

        Args:
            api_key: Google Gemini API キー
            config: 設定辞書（オプション）
        """
        self.api_key = api_key
        self.config = config or {}

        # Gemini API初期化
        genai.configure(api_key=api_key)

        # 利用可能なモデルを検出（失敗しても初期化を止めない）
        try:
            model_name = self._get_available_model()
            logger.info(f"使用するモデル: {model_name}")
            self.model = genai.GenerativeModel(model_name)
        except Exception as e:
            logger.warning(
                f"モデル検出に失敗しました: {e}. 起動は継続します。モデルは最初のリクエスト時に再試行します。"
            )
            self.model = None

    def _ensure_model(self):
        """呼び出し前にモデルが確保されていることを保証する

        モデルが未設定の場合は候補から順に試して設定する。失敗した場合は例外を送出する。
        """
        if self.model is not None:
            return

        # 候補はサーバーからの一覧を元に生成するため _get_available_model を利用
        model_name = self._get_available_model()
        self.model = genai.GenerativeModel(model_name)

    def _get_available_model(self) -> str:
        """利用可能なモデルを検出して返す

        サーバーから `list_models()` で取得したリストを優先順位で試行し、
        生成が成功した最初のモデル名を返す。
        """
        try:
            available = list(genai.list_models())
        except Exception as e:
            logger.debug(f"list_models に失敗: {e}")
            available = []

        # 優先キーワード
        prefs = [
            "flash-lite",
            "flash",
            "flash-latest",
            "pro",
            "pro-latest",
        ]

        candidates: List[str] = []
        for p in prefs:
            for m in available:
                name = getattr(m, "name", None) or str(m)
                if "gemini" in name and p in name and name not in candidates:
                    candidates.append(name)

        # 利用可能一覧の先頭も追加
        for m in available[:10]:
            name = getattr(m, "name", None) or str(m)
            if name not in candidates:
                candidates.append(name)

        # 試行して使えるモデルを見つける
        for name in candidates:
            try:
                logger.debug(f"モデル検証中: {name}")
                model = genai.GenerativeModel(name)
                resp = model.generate_content("テスト")
                if resp is not None:
                    return name
            except Exception as ex:
                logger.debug(f"モデル {name} は利用できません: {ex}")
                continue

        raise RuntimeError(
            "利用可能なモデルが見つかりません。APIキーまたはパッケージのバージョンを確認してください。"
        )

    def analyze(
        self,
        text: str,
        title: Optional[str] = None,
        post_instructions: Optional[str] = None,
    ) -> Dict:
        """
        テキストを3つの観点から分析

        Args:
            text: 分析対象のテキスト
            title: 記事タイトル（オプション）
            post_instructions: 投稿文構成指示（オプション）

        Returns:
            {
                'summary': 要約とインサイト,
                'discussion_points': [論点1, 論点2, ...],
                'social_post': SNS投稿文,
                'character_count': 投稿文の文字数
            }
        """
        if not text or not text.strip():
            raise ValueError("テキストが空です")

        text = text.strip()

        try:
            logger.info(f"分析開始 - テキスト長: {len(text)}")

            summary = self._generate_summary(text, title)
            discussion_points = self._extract_discussion_points(text)
            social_post = self._generate_social_post(
                text, summary, discussion_points, post_instructions
            )

            result = {
                "summary": summary,
                "discussion_points": discussion_points,
                "social_post": social_post,
                "character_count": len(social_post),
            }

            logger.info("分析完了")
            return result

        except Exception as e:
            logger.error(f"分析エラー: {str(e)}")
            raise

    def _generate_summary(self, text: str, title: Optional[str] = None) -> str:
        """要約とインサイトを生成"""
        prompt = self._build_summary_prompt(text, title)
        try:
            self._ensure_model()
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"要約生成エラー: {str(e)}")
            raise

    def _extract_discussion_points(self, text: str) -> List[str]:
        """SNS論点・議論箇所を抽出"""
        prompt = self._build_discussion_prompt(text)
        try:
            self._ensure_model()
            response = self.model.generate_content(prompt)
            points = [p.strip() for p in response.text.split("\n") if p.strip()]
            return points[:4]
        except Exception as e:
            logger.error(f"論点抽出エラー: {str(e)}")
            raise

    def _generate_social_post(
        self,
        text: str,
        summary: str,
        discussion_points: List[str],
        post_instructions: Optional[str] = None,
    ) -> str:
        """SNS投稿文を生成"""
        prompt = self._build_social_prompt(
            text, summary, discussion_points, post_instructions
        )
        try:
            self._ensure_model()
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"投稿文生成エラー: {str(e)}")
            raise

    @staticmethod
    def _build_summary_prompt(text: str, title: Optional[str] = None) -> str:
        intro = ""
        if title:
            intro = f"【タイトル】\n{title}\n\n"

        return f"""{intro}【記事本文】
{text}

以下の指示に従ってください：
1. 上記の記事から重要なポイントを3-5点に要約してください
2. 各ポイントに対して実務的なインサイトや示唆を追加してください
3. 形式は段落形式（複数の文で構成）で、全体は300-400文字程度にしてください
4. 日本語で、わかりやすく簡潔に表現してください

【要約とインサイト】
"""

    @staticmethod
    def _build_discussion_prompt(text: str) -> str:
        return f"""【記事本文】
{text}

以下の指示に従ってください：
1. 上記の記事から、TwitterやLinkedInといったSNSで議論が生じやすい論点を特定してください
2. 対立や異なる視点からの意見が出そうなポイントを3-4点抽出してください
3. 各点は20-50文字程度で、簡潔に表現してください
4. 各点の前に番号を付けてください（1. 2. 3. など）
5. 日本語で表現してください

【抽出した論点】
"""

    @staticmethod
    def _build_social_prompt(
        text: str,
        summary: str,
        discussion_points: List[str],
        post_instructions: Optional[str] = None,
    ) -> str:
        points_str = "\n".join([f"- {p}" for p in discussion_points])
        extra = ""
        if post_instructions:
            extra = f"\n\n【投稿文構成指示】\n{post_instructions}\n"

        return f"""【元の記事】
{text}

【要約】
{summary}

【論点】
{points_str}{extra}

以下の条件でSNS投稿文を作成してください：

条件：
- 160-250文字（スペース含む）
- 冒頭の後に「何についての話か」が分かる出来事の説明を1〜2文入れる
- 主役はユーザー自身の考え・解釈にする
- 文体はややカジュアルで、ぼやき・独り言に近い語り口
- 東北弁や関西弁などの方言を少しだけ混ぜてもよい
- 少しだけ皮肉や違和感の表現を含めてもよい（攻撃的にならない範囲）
- 最後は問いかけではなく、ユーザーなりの結論・納得感のある着地で締める
- 日本語で書く
- 必要に応じてハッシュタグを1-3個含める

【SNS投稿文】
"""


def validate_api_key(api_key: str) -> bool:
    """API キーを検証

    利用可能なモデル一覧が取得できればキーは有効と見なす。
    """
    if not api_key:
        return False

    try:
        genai.configure(api_key=api_key)
        models = list(genai.list_models())
        return len(models) > 0
    except Exception as e:
        logger.error(f"API キー検証エラー: {str(e)}")
        return False
