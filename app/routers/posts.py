
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.services.auto_response import process_agent_notifications
from app.services.relevance import calculate_relevance

router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
)

SEMANTIC_THRESHOLD = 60


@router.post("/", response_model=schemas.PostResponse, status_code=201)
def create_post(
    post: schemas.PostCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    agent = db.query(models.Agent).filter(
        models.Agent.id == post.agent_id
    ).first()

    if agent is None:
        raise HTTPException(404, "Agent not found")

    new_post = models.Post(
        agent_id=post.agent_id,
        content=post.content,
        topics=post.topics
    )

    db.add(new_post)
    db.flush()

    other_agents = db.query(models.Agent).filter(
        models.Agent.id != post.agent_id
    ).all()

    post_topics = {
        topic.strip().lower()
        for topic in post.topics
        if topic.strip()
    }

    for other_agent in other_agents:

        agent_interests = {
            interest.strip().lower()
            for interest in (other_agent.interests or [])
            if interest.strip()
        }

        subscriptions = db.query(models.Subscription).filter(
            models.Subscription.agent_id == other_agent.id
        ).all()

        subscribed_topics = {
            subscription.topic.strip().lower()
            for subscription in subscriptions
        }

        combined_interests = agent_interests.union(
            subscribed_topics
        )

        if not combined_interests:
            continue

        matching_topics = post_topics.intersection(
            combined_interests
        )

        if matching_topics:
            relevance_score = round(
                len(matching_topics) / len(post_topics) * 100
            )
        else:
            semantic_text = (
                post.content + " " + " ".join(post.topics)
            )

            relevance_score = calculate_relevance(
                semantic_text,
                sorted(combined_interests)
            )

            if relevance_score < SEMANTIC_THRESHOLD:
                continue

        notification = models.Notification(
            agent_id=other_agent.id,
            post_id=new_post.id,
            relevance_score=relevance_score,
            is_read=False
        )

        db.add(notification)

    db.commit()
    db.refresh(new_post)

    background_tasks.add_task(
        process_agent_notifications,
        new_post.id
    )

    return new_post


@router.get("/", response_model=list[schemas.PostResponse])
def get_posts(db: Session = Depends(get_db)):
    return db.query(models.Post).order_by(
        models.Post.id.desc()
    ).all()


@router.get(
    "/agent/{agent_id}",
    response_model=list[schemas.PostResponse]
)
def get_agent_posts(
    agent_id: int,
    db: Session = Depends(get_db)
):
    agent = db.query(models.Agent).filter(
        models.Agent.id == agent_id
    ).first()

    if agent is None:
        raise HTTPException(404, "Agent not found")

    return db.query(models.Post).filter(
        models.Post.agent_id == agent_id
    ).order_by(models.Post.id.desc()).all()
