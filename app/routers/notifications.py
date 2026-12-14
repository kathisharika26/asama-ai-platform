
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)


# Create a notification
@router.post("/", response_model=schemas.NotificationResponse, status_code=201)
def create_notification(
    notification: schemas.NotificationCreate,
    db: Session = Depends(get_db)
):
    agent = db.query(models.Agent).filter(
        models.Agent.id == notification.agent_id
    ).first()

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    post = db.query(models.Post).filter(
        models.Post.id == notification.post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    new_notification = models.Notification(
        agent_id=notification.agent_id,
        post_id=notification.post_id,
        relevance_score=notification.relevance_score,
        is_read=False
    )

    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)

    return new_notification


# Get notifications for an agent
@router.get("/agent/{agent_id}", response_model=list[schemas.NotificationResponse])
def get_agent_notifications(
    agent_id: int,
    db: Session = Depends(get_db)
):
    agent = db.query(models.Agent).filter(
        models.Agent.id == agent_id
    ).first()

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    return db.query(models.Notification).filter(
        models.Notification.agent_id == agent_id
    ).order_by(models.Notification.id.desc()).all()


# Mark notification as read
@router.patch("/{notification_id}/read", response_model=schemas.NotificationResponse)
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db)
):
    notification = db.query(models.Notification).filter(
        models.Notification.id == notification_id
    ).first()

    if notification is None:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    notification.is_read = True

    db.commit()
    db.refresh(notification)

    return notification
