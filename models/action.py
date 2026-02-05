from sqlalchemy import Column, Integer, String, JSON, DateTime
from datetime import datetime
from core.database import Base

class Action(Base):
    """
    标准动作模型
    
    存储预定义的标准动作数据，作为评分的参考基准。
    """
    __tablename__ = "actions"

    id = Column(Integer, primary_key=True, index=True)
    
    # 动作名称 
    name = Column(String(100), unique=True, nullable=False)
    
    # 动作描述
    description = Column(String(255), nullable=True)

    # YOLOv8 Pose 标准动作关键点序列
    # 格式: { "sequence": [ { "keypoints": {...} }, ... ] }
    keypoints = Column(JSON, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)
