from pydantic import BaseModel
from typing import Dict, List

class ScoreOut(BaseModel):
    """
    评分结果响应模型

    包含评分记录 ID、总分、各关节得分、文字反馈。
    """
    score_id: int
    total_score: float
    joint_scores: Dict[str, float]
    feedback: List[str]
