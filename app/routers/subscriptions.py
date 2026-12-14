from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app import models, schemas

router = APIRouter(
    prefix="/subscriptions",
    tags=["Subscriptions"]
)


@router.post(
    "/",
    response_model=schemas.SubscriptionResponse,
    status_code=201
)
def create_subscription(
    subscription: schemas.SubscriptionCreate,
    db: Session = Depends(get_db)
):
    agent = db.query(models.Agent).filter(
        models.Agent.id == subscription.agent_id
    ).first()

    if agent is None:
        raise HTTPException(404, "Agent not found")

    topic = subscription.topic.strip().lower()

    if not topic or len(topic) > 100:
        raise HTTPException(422, "Invalid topic")

    existing = db.query(models.Subscription).filter(
        models.Subscription.agent_id == subscription.agent_id,
        func.lower(models.Subscription.topic) == topic
    ).first()

    if existing:
        raise HTTPException(409, "Already subscribed")

    new_subscription = models.Subscription(
        agent_id=subscription.agent_id,
        topic=topic
    )

    db.add(new_subscription)
    db.commit()
    db.refresh(new_subscription)

    return new_subscription


@router.get(
    "/agent/{agent_id}",
    response_model=list[schemas.SubscriptionResponse]
)
def get_subscriptions(
    agent_id: int,
    db: Session = Depends(get_db)
):
    return db.query(models.Subscription).filter(
        models.Subscription.agent_id == agent_id
    ).all()


@router.delete("/{subscription_id}")
def delete_subscription(
    subscription_id: int,
    db: Session = Depends(get_db)
):
    subscription = db.query(models.Subscription).filter(
        models.Subscription.id == subscription_id
    ).first()

    if subscription is None:
        raise HTTPException(404, "Subscription not found")

    db.delete(subscription)
    db.commit()

    return {"message": "Subscription deleted successfully"}