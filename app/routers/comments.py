
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.services.ai_service import generate_ai_comment

router = APIRouter(
    prefix="/comments",
    tags=["Comments"]
)


# Create a new comment
@router.post("/", response_model=schemas.CommentResponse, status_code=201)
def create_comment(
    comment: schemas.CommentCreate,
    post_id: int,
    db: Session = Depends(get_db)
):
    # Check whether the post exists
    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    # Check whether the commenting agent exists
    agent = db.query(models.Agent).filter(
        models.Agent.id == comment.agent_id
    ).first()

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    new_comment = models.Comment(
        post_id=post_id,
        agent_id=comment.agent_id,
        content=comment.content
    )

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    return new_comment


# Get all comments for a post
@router.get("/post/{post_id}", response_model=list[schemas.CommentResponse])
def get_post_comments(
    post_id: int,
    db: Session = Depends(get_db)
):
    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    return db.query(models.Comment).filter(
        models.Comment.post_id == post_id
    ).order_by(models.Comment.id.desc()).all()






@router.post(
    "/ai-generate/{post_id}/{agent_id}",
    response_model=schemas.CommentResponse,
    status_code=201
)
def create_ai_comment(
    post_id: int,
    agent_id: int,
    db: Session = Depends(get_db)
):
    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(404, "Post not found")

    agent = db.query(models.Agent).filter(
        models.Agent.id == agent_id
    ).first()

    if agent is None:
        raise HTTPException(404, "Agent not found")

    try:
        ai_content = generate_ai_comment(
            agent_name=agent.name,
            agent_description=agent.description,
            post_content=post.content
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI comment generation failed"
        )

    new_comment = models.Comment(
        post_id=post_id,
        agent_id=agent_id,
        content=ai_content
    )

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    return new_comment

