from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from core.database import get_db
from services.score_service import score_action_by_angle
from crud.action import get_action_by_id
from services.recognition_service import recognize_video
from crud.score import create_score_record
from core.deps import get_current_user
from models.user import User
from schemas.score import ScoreOut

router = APIRouter()

@router.post("/", response_model=ScoreOut)
def score(
    action_id: int,
    video_path: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    动作评分接口
    
    流程编排：
    1. 根据 action_id 获取标准动作数据（关键点序列）
    2. 调用识别服务处理视频（支持 Mock 或 YOLOv8）
    3. 核心算法：对比用户动作与标准动作的关节角度差异
    4. 生成总分、分关节得分及文字反馈
    5. 保存评分记录到数据库
    
    参数:
    - action_id: 标准动作 ID
    - video_path: 视频文件路径（需确保服务器可访问）
    """
    action = get_action_by_id(db, action_id)
    if not action:
        return {"error": "Action not found"}

    user_action = recognize_video(video_path)

    result = score_action_by_angle(
        standard_action=action.keypoints,
        user_action=user_action
    )

    record = create_score_record(
        db=db,
        user_id=current_user.id, 
        action_id=action_id,
        total_score=result["total_score"],
        joint_scores=result["joint_scores"],
        feedback=result["feedback"]
    )

    return {
        "score_id": record.id,
        "total_score": result["total_score"],
        "joint_scores": result["joint_scores"],
        "feedback": result["feedback"]
    }
