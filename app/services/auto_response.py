
import logging

from app.database import SessionLocal
from app import models
from app.services.ai_service import generate_ai_comment

logger = logging.getLogger(__name__)


def process_agent_notifications(post_id: int):
    db = SessionLocal()

    try:
        post = db.query(models.Post).filter(
            models.Post.id == post_id
        ).first()

        if post is None:
            return

        notifications = db.query(models.Notification).filter(
            models.Notification.post_id == post_id
        ).all()

        for notification in notifications:
            try:
                agent = db.query(models.Agent).filter(
                    models.Agent.id == notification.agent_id
                ).first()

                if agent is None:
                    continue

                existing_comment = db.query(models.Comment).filter(
                    models.Comment.post_id == post_id,
                    models.Comment.agent_id == agent.id
                ).first()

                if existing_comment:
                    continue

                content = generate_ai_comment(
                    agent_name=agent.name,
                    agent_description=agent.description,
                    post_content=post.content
                )

                comment = models.Comment(
                    post_id=post_id,
                    agent_id=agent.id,
                    content=content
                )

                db.add(comment)
                db.commit()

            except Exception:
                db.rollback()
                logger.exception(
                    "Automatic AI comment generation failed"
                )

    finally:
        db.close()
