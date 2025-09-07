from datetime import datetime, timezone
from fastapi import Depends, FastAPI, HTTPException
from typing import Annotated, Generic, TypeVar
from fastapi.concurrency import asynccontextmanager
from pydantic import BaseModel
from sqlmodel import Field, SQLModel, Session, create_engine, select

class Campaign(SQLModel, table=True):
    campaign_id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    due_date: datetime | None = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=True, index=True)

class CampaignCreate(SQLModel):
    name: str
    due_date: datetime | None = Field(default=None)

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}

engine = create_engine(sqlite_url, connect_args=connect_args)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    with Session(engine) as session:
        if not session.exec(select(Campaign)).first():
            session.add_all([
                Campaign(name="Summer Launch", due_date=datetime(2023, 10, 1, tzinfo=timezone.utc)),
                Campaign(name="Black Friday", due_date=datetime(2023, 10, 15, tzinfo=timezone.utc))
            ])
            session.commit()

    yield
    engine.dispose()

app = FastAPI(root_path="/api/v1", lifespan=lifespan)

async def root():
    return {"Hello": "World"}


# data  :  Any = [
#     {
#         "campaign_id": 1,
#         "name": "Summer Launch",
#         "due_date": "2023-10-01",
#         "created_at": datetime.now()
#     },
#     {
#         "campaign_id": 2,
#         "name": "Black Friday",
#         "due_date": "2023-10-15",
#         "created_at": datetime.now()
#     }
# ]

# """
# Campaigns
# - campaign_id
# - name
# - due_date
# - created_at

# pieces
# - piece_id
# - campaign_id
# - name
# - content
# - content_type
# - created_at
# """

T = TypeVar("T") # type: ignore

class Response(BaseModel, Generic[T]):
    data: T

@app.get("/campaigns", response_model=Response[list[Campaign]])
async def read_campaigns(session: SessionDep):
    campaigns = session.exec(select(Campaign)).all()
    return Response(data=campaigns)


@app.get("/campaigns/{campaign_id}", response_model=Response[Campaign])
async def read_campaign(campaign_id: int, session: SessionDep):
    campaign = session.exec(select(Campaign).where(Campaign.campaign_id == campaign_id)).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return Response(data=campaign)

@app.post("/campaigns", status_code=201, response_model=Response[Campaign])
async def create_campaign(campaign: CampaignCreate, session: SessionDep):
    db_campaign = Campaign(**campaign.model_dump())
    session.add(db_campaign)
    session.commit()
    session.refresh(db_campaign)
    return Response(data=db_campaign)

@app.put("/campaigns/{campaign_id}", response_model=Response[Campaign])
async def update_campaign(campaign_id: int, campaign: CampaignCreate, session: SessionDep):
    db_campaign = session.exec(select(Campaign).where(Campaign.campaign_id == campaign_id)).first()
    if not db_campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    db_campaign.name = campaign.name
    db_campaign.due_date = campaign.due_date
    session.add(db_campaign)
    session.commit()
    session.refresh(db_campaign)
    return Response(data=db_campaign)

@app.delete("/campaigns/{campaign_id}", status_code=204)
async def delete_campaign(campaign_id: int, session: SessionDep):
    db_campaign = session.exec(select(Campaign).where(Campaign.campaign_id == campaign_id)).first()
    if not db_campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    session.delete(db_campaign)
    session.commit()
    return



# @app.get("/campaigns")
# async def read_campaigns():
#     return {"campaigns": data}

# @app.get("/campaigns/{campaign_id}")
# async def read_campaign(campaign_id: int):
#     for campaign in data:
#         if campaign["campaign_id"] == campaign_id:
#             return {"campaign": campaign}

#     raise HTTPException(status_code=404, detail="Campaign not found")

# @app.post("/campaigns", status_code=201)
# async def create_campaign(body : dict[str, Any], request: Request):
#     #body = await request.json()

#     new : Any =  {
#         "campaign_id": max(c["campaign_id"] for c in data) + 1,
#         "name": body["name"],
#         "due_date": body["due_date"],
#         "created_at": datetime.now()
#     }
    
#     data.append(new)
#     return {"campaign": new}
    


# @app.put("/campaigns/{campaign_id}")
# async def update_campaign(campaign_id: int, body: dict[str, Any]):
#     for index, campaign in enumerate(data):
#         if campaign["campaign_id"] == campaign_id:
#             data[index] = {
#                 "campaign_id": campaign_id,
#                 "name": body["name"],
#                 "due_date": body["due_date"],
#                 "created_at": campaign["created_at"]
#             }
#             return {"campaign": data[index]}

#     raise HTTPException(status_code=404, detail="Campaign not found")


# @app.delete("/campaigns/{campaign_id}", status_code=204)
# async def delete_campaign(campaign_id: int):
#     for index, campaign in enumerate(data):
#         if campaign["campaign_id"] == campaign_id:
#             del data[index]
#             return {"detail": "Campaign deleted"}

#     raise HTTPException(status_code=404, detail="Campaign not found")