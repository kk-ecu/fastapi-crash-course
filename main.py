from datetime import datetime
from xxlimited import new
from fastapi import FastAPI, HTTPException, Request
from typing import Any

app = FastAPI(root_path="/api/v1")

@app.get("/")
async def root():
    return {"Hello": "World"}


data  :  Any = [
    {
        "campaign_id": 1,
        "name": "Summer Launch",
        "due_date": "2023-10-01",
        "created_at": datetime.now()
    },
    {
        "campaign_id": 2,
        "name": "Black Friday",
        "due_date": "2023-10-15",
        "created_at": datetime.now()
    }
]

"""
Campaigns
- campaign_id
- name
- due_date
- created_at

pieces
- piece_id
- campaign_id
- name
- content
- content_type
- created_at
"""

@app.get("/campaigns")
async def read_campaigns():
    return {"campaigns": data}

@app.get("/campaigns/{campaign_id}")
async def read_campaign(campaign_id: int):
    for campaign in data:
        if campaign["campaign_id"] == campaign_id:
            return {"campaign": campaign}

    raise HTTPException(status_code=404, detail="Campaign not found")

@app.post("/campaigns", status_code=201)
async def create_campaign(body : dict[str, Any], request: Request):
    #body = await request.json()

    new : Any =  {
        "campaign_id": max(c["campaign_id"] for c in data) + 1,
        "name": body["name"],
        "due_date": body["due_date"],
        "created_at": datetime.now()
    }
    
    data.append(new)
    return {"campaign": new}
    


@app.put("/campaigns/{campaign_id}")
async def update_campaign(campaign_id: int, body: dict[str, Any]):
    for index, campaign in enumerate(data):
        if campaign["campaign_id"] == campaign_id:
            data[index] = {
                "campaign_id": campaign_id,
                "name": body["name"],
                "due_date": body["due_date"],
                "created_at": campaign["created_at"]
            }
            return {"campaign": data[index]}

    raise HTTPException(status_code=404, detail="Campaign not found")


@app.delete("/campaigns/{campaign_id}", status_code=204)
async def delete_campaign(campaign_id: int):
    for index, campaign in enumerate(data):
        if campaign["campaign_id"] == campaign_id:
            del data[index]
            return {"detail": "Campaign deleted"}

    raise HTTPException(status_code=404, detail="Campaign not found")