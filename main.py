from fastapi import FastAPI
from api import auth, user, action, video, recognize, score

# 创建 FastAPI 应用实例
app = FastAPI(title="AI 体育教学后端系统")

# 注册各个模块的路由
app.include_router(auth.router, prefix="/auth", tags=["认证模块"])
app.include_router(user.router, prefix="/users", tags=["用户模块"])
app.include_router(action.router, prefix="/actions", tags=["动作模块"])
app.include_router(video.router, prefix="/videos", tags=["视频模块"])
app.include_router(recognize.router, prefix="/recognize", tags=["识别模块"])
app.include_router(score.router, prefix="/scores", tags=["评分模块"])
