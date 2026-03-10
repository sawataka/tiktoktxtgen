"""
TikTok Text Generator - Flask メインアプリケーション
Google Gemini API を使用して、記事をSNS向け短文に自動変換
"""

import logging
import os
from flask import Flask, render_template, jsonify, request
from api.analyzer import GeminiAnalyzer, validate_api_key
from config import config

# ロガー設定
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Flask アプリケーション初期化
app = Flask(__name__)
env = os.getenv("FLASK_ENV", "development")
app.config.from_object(config[env])

# Gemini Analyzer 初期化（グローバル）
analyzer = None


@app.before_request
def init_analyzer():
    """リクエスト前に Analyzer を初期化（必要に応じて）"""
    global analyzer
    if analyzer is None:
        api_key = app.config.get("GEMINI_API_KEY")
        if not api_key:
            logger.error("GEMINI_API_KEY が設定されていません")
            return
        analyzer = GeminiAnalyzer(api_key, app.config)


@app.route("/")
def index():
    """メインページ（HTML提供）"""
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """テキストを分析するAPIエンドポイント"""

    try:
        data = request.get_json()
        if not data:
            return (
                jsonify({"status": "error", "message": "リクエストボディが空です"}),
                400,
            )

        text = data.get("text", "").strip()
        title = data.get("title", "").strip() if data.get("title") else None
        post_instructions = data.get("post_instructions") or None

        # 入力バリデーション
        if not text:
            return jsonify({"status": "error", "message": "テキストが空です"}), 400

        max_length = app.config.get("MAX_TEXT_LENGTH", 10000)
        if len(text) > max_length:
            return (
                jsonify(
                    {
                        "status": "error",
                        "message": f"テキストが長すぎます（最大{max_length}文字）",
                    }
                ),
                400,
            )

        # Analyzer の確認
        if analyzer is None:
            return (
                jsonify({"status": "error", "message": "API キーが設定されていません"}),
                500,
            )

        logger.info(f"分析リクエスト - テキスト長: {len(text)}")

        # 分析実行
        result = analyzer.analyze(text, title, post_instructions)

        return jsonify({"status": "success", "data": result}), 200

    except ValueError as e:
        logger.warning(f"バリデーションエラー: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 400

    except Exception as e:
        logger.error(f"分析エラー: {str(e)}")
        return (
            jsonify(
                {
                    "status": "error",
                    "message": f"分析処理中にエラーが発生しました: {str(e)}",
                }
            ),
            500,
        )


@app.route("/api/regenerate_post", methods=["POST"])
def regenerate_post():
    """既存の要約・論点・本文からSNS投稿文のみ再生成する"""
    try:
        data = request.get_json()
        if not data:
            return (
                jsonify({"status": "error", "message": "リクエストボディが空です"}),
                400,
            )

        text = data.get("text", "").strip()
        summary = data.get("summary") or ""
        discussion_points = data.get("discussion_points") or []
        post_instructions = data.get("post_instructions") or None

        if not text:
            return jsonify({"status": "error", "message": "テキストが空です"}), 400

        if analyzer is None:
            return (
                jsonify({"status": "error", "message": "API キーが設定されていません"}),
                500,
            )

        social_post = analyzer._generate_social_post(
            text, summary, discussion_points, post_instructions
        )

        return (
            jsonify(
                {
                    "status": "success",
                    "data": {
                        "social_post": social_post,
                        "character_count": len(social_post),
                    },
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"再生成エラー: {str(e)}")
        return (
            jsonify(
                {
                    "status": "error",
                    "message": f"投稿文再生成中にエラーが発生しました: {str(e)}",
                }
            ),
            500,
        )


@app.route("/api/health", methods=["GET"])
def health():
    """ヘルスチェックエンドポイント"""
    api_key = app.config.get("GEMINI_API_KEY")

    if not api_key:
        return (
            jsonify({"status": "error", "message": "API キーが設定されていません"}),
            500,
        )

    is_valid = validate_api_key(api_key)

    return jsonify(
        {"status": "ok" if is_valid else "error", "api_key_valid": is_valid}
    ), (200 if is_valid else 500)


@app.errorhandler(404)
def not_found(error):
    """404 エラーハンドラー"""
    return jsonify({"status": "error", "message": "ページが見つかりません"}), 404


@app.errorhandler(500)
def internal_error(error):
    """500 エラーハンドラー"""
    logger.error(f"内部エラー: {str(error)}")
    return (
        jsonify({"status": "error", "message": "内部サーバーエラーが発生しました"}),
        500,
    )


if __name__ == "__main__":
    logger.info("アプリケーション起動")
    app.run(host="0.0.0.0", port=5000, debug=app.config.get("DEBUG", False))
