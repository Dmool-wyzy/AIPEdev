# AI 体育教学后端系统

本项目基于 FastAPI + SQLAlchemy + Pydantic + JWT，提供用户认证、动作管理、视频上传、识别与评分等能力，并支持 YOLOv8 Pose 作为识别后端。

## 功能模块
- 认证模块（/auth）：注册、登录（OAuth2 Password Flow）
- 用户模块（/users）：获取当前用户信息、用户列表
- 动作模块（/actions）：创建、查询、更新、删除标准动作
- 视频模块（/videos）：上传视频文件、查看视频列表、查看我的视频
- 识别模块（/recognize）：对指定视频进行姿态识别（Mock 或 YOLOv8）
- 评分模块（/scores）：对用户视频进行动作评分（角度算法）

## 快速开始
1. 安装依赖（确保 Python >= 3.10）
   ```bash
   pip install -r requirements.txt  # 如果不存在，请手动安装：
   pip install fastapi uvicorn sqlalchemy pymysql pydantic bcrypt python-jose
   pip install ultralytics opencv-python  # YOLOv8 与 OpenCV（可选）
   ```
2. 配置环境变量（可选）
   - `DATABASE_URL`：默认使用本地 MySQL，例如 `mysql+pymysql://root:password@localhost:3306/fastapi_db`
   - `SECRET_KEY`：JWT 密钥（生产环境请修改）
   - `USE_MOCK`：是否启用识别 Mock 模式（`True`/`False`）
   - `YOLO_MODEL_PATH`：YOLOv8 Pose 模型路径（默认 `yolov8n-pose.pt`）
3. 启动服务
   ```bash
   uvicorn main:app --reload
   ```
4. 打开 Swagger 文档：`http://localhost:8000/docs`

## YOLOv8 使用说明
- 默认使用 Mock 模式（返回随机关键点），若要启用真实识别：
  - 设置环境变量：`USE_MOCK=False`
  - 确保已安装 `ultralytics` 与 `opencv-python`
  - 首次运行会自动下载 `yolov8n-pose.pt`，也可手动放置并设置 `YOLO_MODEL_PATH`

## 端到端流程（示例）
1. 注册：`POST /auth/register` 传入 `{ "username": "...", "password": "..." }`
2. 登录：`POST /auth/login` 使用 OAuth2 表单（Swagger 的 Authorize）
3. 上传视频：`POST /videos/upload` 以 Multipart 方式上传文件
4. 创建动作：`POST /actions/` 提供 `name/description/keypoints`（关键点数据结构见识别模块）
5. 评分：`POST /scores/?action_id=...&video_path=...`

## 目录结构与约定
- `core/`：全局配置、数据库、依赖与安全工具
- `models/`：SQLAlchemy ORM 模型
- `schemas/`：Pydantic 模式（请求/响应）
- `crud/`：数据库访问封装
- `services/`：业务逻辑（识别、评分、认证等）
- `api/`：路由层，仅编排与调用，不写业务
- `tests/`：端到端测试

约定：
- 路由层尽量返回 `schemas` 定义的响应模型（响应 `response_model=...`）
- 服务层/CRUD 层互相分离，遵循“路由→服务→CRUD→模型”的调用链
- Pydantic V2 使用 `from_attributes=True` 兼容 ORM 对象返回

## 常见问题
- 无法加载 YOLO：检查依赖安装与 `USE_MOCK=False`；在服务器无法联网时，手动下载模型到本地并设置 `YOLO_MODEL_PATH`
- 认证失败：确认 Swagger 使用 Authorize 设置 Bearer Token；登录接口采用表单参数而非 JSON
- MySQL 连接失败：检查 `DATABASE_URL`、数据库权限与服务状态；`pool_pre_ping=True` 可避免长连断开

