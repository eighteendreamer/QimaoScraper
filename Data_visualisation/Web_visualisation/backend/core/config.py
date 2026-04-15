import os

class Settings:
    PROJECT_NAME: str = "Novel Data Insight Dashboard"
    API_V1_STR: str = "/api/v1"
    # MySQL 连接配置
    # Host: 172.31.142.67 (WSL_MySQL)
    # User: root
    # Password: qwer4321 (Derived from project context)
    # Database: QimaoScraper_Feature_Data
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "mysql+pymysql://admin:qwer4321@47.109.194.175:3306/QimaoScraper_Feature_Data"
    )

settings = Settings()
