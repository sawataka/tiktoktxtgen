import os
from dotenv import load_dotenv

# .envファイルから環境変数を読み込む
load_dotenv()


class Config:
    """基本設定"""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    DEBUG = os.getenv("FLASK_DEBUG", False)

    # API設定
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    # アプリケーション制限
    MAX_TEXT_LENGTH = int(os.getenv("MAX_TEXT_LENGTH", 10000))
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", 30))

    # Gemini出力設定
    SUMMARY_LENGTH = "300-400"
    DISCUSSION_POINTS_COUNT = 3
    DISCUSSION_POINT_LENGTH = "20-50"
    SOCIAL_POST_LENGTH = "160-300"


class DevelopmentConfig(Config):
    """開発環境設定"""

    DEBUG = True


class ProductionConfig(Config):
    """本番環境設定"""

    DEBUG = False


# 環境に応じた設定を選択
config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
