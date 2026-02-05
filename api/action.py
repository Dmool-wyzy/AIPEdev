from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from core.database import get_db
from schemas.action import ActionCreate, ActionUpdate, ActionOut
from services import action_service

router = APIRouter()

@router.post("/", response_model=ActionOut)
def create_action(action: ActionCreate, db: Session = Depends(get_db)):
    """
    创建标准动作
    
    参数:
    - action: 动作数据，包含名称、描述和关键点序列
    """
    return action_service.create_action(db, action)

@router.get("/{action_id}", response_model=ActionOut)
def get_action(action_id: int, db: Session = Depends(get_db)):
    """
    获取动作详情
    """
    return action_service.get_action(db, action_id)

@router.get("/", response_model=list[ActionOut])
def list_actions(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    """
    获取动作列表（分页）
    """
    return action_service.list_actions(db, skip, limit)

@router.put("/{action_id}", response_model=ActionOut)
def update_action(
    action_id: int,
    action: ActionUpdate,
    db: Session = Depends(get_db)
):
    """
    更新动作信息
    """
    return action_service.update_action(db, action_id, action)

@router.delete("/{action_id}")
def delete_action(action_id: int, db: Session = Depends(get_db)):
    """
    删除动作
    """
    action_service.delete_action(db, action_id)
    return {"message": "Action deleted successfully"}
