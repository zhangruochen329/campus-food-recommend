"""
项目配置文件：数据库连接、高德地图 API Key、应用密钥等。
"""

import os


class Config:
    """应用基础配置"""

    SECRET_KEY = os.environ.get('SECRET_KEY', 'food-recommend-secret-key-2024')

    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '123456')
    MYSQL_HOST = os.environ.get('MYSQL_HOST', '127.0.0.1')
    MYSQL_PORT = os.environ.get('MYSQL_PORT', '3306')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'food_recommend')

    USE_SQLITE = os.environ.get('USE_SQLITE', 'true').lower() == 'true'
    if USE_SQLITE:
        SQLALCHEMY_DATABASE_URI = 'sqlite:///food_recommend.db'
    else:
        SQLALCHEMY_DATABASE_URI = (
            f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}'
            f'@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}?charset=utf8mb4'
        )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False

    # 高德地图 Key 请通过环境变量配置，避免把真实密钥提交到公开仓库。
    AMAP_API_KEY = os.environ.get('AMAP_API_KEY', '')
    AMAP_SECURITY_JS_CODE = os.environ.get('AMAP_SECURITY_JS_CODE', '')

    AMAP_GEOCODE_URL = 'https://restapi.amap.com/v3/geocode/geo'
    AMAP_REVERSE_GEOCODE_URL = 'https://restapi.amap.com/v3/geocode/regeo'
    AMAP_POI_SEARCH_URL = 'https://restapi.amap.com/v3/place/around'
    AMAP_DIRECTION_URL = 'https://restapi.amap.com/v3/direction/driving'

    CAMPUS_NAME = '烟台科技学院'
    CAMPUS_ADDRESS = '中国山东省烟台市蓬莱区海滨西路1001号'
    CAMPUS_LAT = 37.8176
    CAMPUS_LNG = 120.7424
    CAMPUS_RADIUS = 3000


class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True


class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False


config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
}
