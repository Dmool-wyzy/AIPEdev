from fastapi import APIRouter
from services.recognition_service import recognize_video
from schemas.recognition import RecognizeOut

router = APIRouter()

@router.post("/", response_model=RecognizeOut)
def recognize(video_path: str):
    """
    视频姿态识别接口

    参数：
    - video_path: 视频文件路径（当前阶段直接传服务器上的绝对路径或相对路径）

    返回：
    - 识别结果，包含关键点序列
    """
    return recognize_video(video_path)
