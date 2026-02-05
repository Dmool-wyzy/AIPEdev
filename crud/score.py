from sqlalchemy.orm import Session
from models.score import ScoreRecord

def create_score_record(
    db: Session,
    user_id: int | None,
    action_id: int,
    total_score: float,
    joint_scores: dict,
    feedback: list
):
    """
    创建评分记录

    :param db: 数据库会话
    :param user_id: 用户 ID (可为空)
    :param action_id: 动作 ID
    :param total_score: 总分
    :param joint_scores: 关节得分详情 (字典)
    :param feedback: 反馈建议列表
    :return: 创建后的评分记录实例
    """
    record = ScoreRecord(
        user_id=user_id,
        action_id=action_id,
        total_score=total_score,
        joint_scores=joint_scores,
        feedback=feedback
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record
