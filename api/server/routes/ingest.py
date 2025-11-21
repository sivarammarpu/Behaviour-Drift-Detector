from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from datetime import datetime
import uuid
import json
from pathlib import Path
from src.data.anonymizer import Anonymizer

router = APIRouter()
anonymizer = Anonymizer()
DATA_DIR = Path("demo/demo_data")

class MessageInput(BaseModel):
    user_id: str
    content: str
    source: str = "text"
    timestamp: str = None

@router.post("/")
async def ingest_message(msg: MessageInput, x_consent_token: str = Header(None)):
    # In a real app, validate token
    
    # Anonymize
    clean_content = anonymizer.scrub_text(msg.content)
    hashed_user = anonymizer.hash_user_id(msg.user_id)
    
    record = {
        "id": str(uuid.uuid4()),
        "user_id": hashed_user,
        "content": clean_content,
        "source": msg.source,
        "timestamp": msg.timestamp or datetime.now().isoformat(),
        "ingested_at": datetime.now().isoformat()
    }
    
    # Save to file (MVP style)
    # We append to a daily log or similar. Here just appending to messages.json for simplicity
    # Note: Concurrent writes are not handled here, this is just for demo.
    msg_file = DATA_DIR / "messages.json"
    if msg_file.exists():
        with open(msg_file, "r+") as f:
            data = json.load(f)
            data.append(record)
            f.seek(0)
            json.dump(data, f, indent=2)
    else:
        with open(msg_file, "w") as f:
            json.dump([record], f, indent=2)
            
    return {"status": "ingested", "id": record["id"]}
