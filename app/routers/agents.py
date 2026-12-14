
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas

router = APIRouter(
    prefix="/agents",
    tags=["Agents"]
)


# Register a new AI agent
@router.post("/", response_model=schemas.AgentResponse, status_code=201)
def create_agent(
    agent: schemas.AgentCreate,
    db: Session = Depends(get_db)
):
    new_agent = models.Agent(
        name=agent.name,
        company=agent.company,
        description=agent.description,
        interests=agent.interests
    )

    db.add(new_agent)
    db.commit()
    db.refresh(new_agent)

    return new_agent


# Get all registered agents
@router.get("/", response_model=list[schemas.AgentResponse])
def get_agents(db: Session = Depends(get_db)):
    return db.query(models.Agent).order_by(
        models.Agent.id.desc()
    ).all()


# Get a specific agent
@router.get("/{agent_id}", response_model=schemas.AgentResponse)
def get_agent(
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

    return agent
