from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from core.database import Base

class ScoreRecord(Base):
    """
    评分记录模型
    
    存储用户每次动作练习的评分结果、关节得分和AI反馈。
    """
    __tablename__ = "score_records"

    id = Column(Integer, primary_key=True, index=True)

    # 关联用户 (可为空，支持匿名测试)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # 关联标准动作
    action_id = Column(Integer, ForeignKey("actions.id"), nullable=False)

    # 总分 (0-100)
    total_score = Column(Float, nullable=False)

    # 各关节得分详情 (JSON)
    # 格式: { "left_knee": 85.5, "right_knee": 90.0, ... }
    joint_scores = Column(JSON, nullable=False)
    
    # AI 建议反馈 (JSON List)
    # 格式: ["左膝弯曲幅度不足", "动作节奏良好"]
    feedback = Column(JSON, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
