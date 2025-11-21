from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()

class ConsentUpdate(BaseModel):
    user_id: str
    consented: bool

@router.post("/")
async def update_consent(update: ConsentUpdate):
    # In a real app, update DB and trigger deletion if false
    if not update.consented:
        print(f"User {update.user_id} revoked consent. Triggering deletion workflow...")
        # trigger_deletion(update.user_id)
    
    return {
        "status": "updated", 
        "user_id": update.user_id, 
        "consented": update.consented,
        "timestamp": datetime.now().isoformat()
    }
