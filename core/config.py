import os

# =============================================================================
# 全局配置模块
# =============================================================================

# 安全密钥 (生产环境务必修改)
SECRET_KEY = os.getenv("SECRET_KEY", "change_this_in_production")

# JWT 签名算法
ALGORITHM = "HS256"

# Access Token 过期时间 (分钟)
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24

# =============================================================================
# 数据库配置
# =============================================================================
# 默认使用本地 MySQL 数据库
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:wyzy11001@localhost:3306/fastapi_db")

# =============================================================================
# AI 服务配置
# =============================================================================
# 是否启用 Mock 模式 (True: 返回随机数据, False: 启用真实 YOLO 识别)
USE_MOCK = os.getenv("USE_MOCK", "True").lower() == "true"

# YOLO 模型路径
YOLO_MODEL_PATH = os.getenv("YOLO_MODEL_PATH", "yolov8n-pose.pt")
