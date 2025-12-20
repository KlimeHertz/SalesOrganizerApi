from typing import List
from fastapi import FastAPI, Header, HTTPException, Request, APIRouter, Depends, status
from sqlmodel import SQLModel, select, Session, delete
from ...models import Email, generate_id
from ...schemas import CreateEmail, EmailCreateResponse
from ..deps import get_db_session
from ...core.processTriggEmail import processTriggEmail
import hmac
import hashlib
import base64
import os

APP_SECRET = os.getenv("EMAIL_HOOK_SECRET", "CHANGE_ME")

def verifySignature(raw_body: bytes, signature_b64: str) -> None:
    """
    signature_b64 is base64(HMAC_SHA256(secret, raw_body))
    """
    mac = hmac.new(APP_SECRET.encode("utf-8"), raw_body, hashlib.sha256).digest()
    expected_b64 = base64.b64encode(mac).decode("utf-8")

    # constant-time compare
    if not hmac.compare_digest(expected_b64, signature_b64):
        raise HTTPException(status_code=401, detail="Invalid signature")


router = APIRouter(prefix="/emails", tags=["emails"])

@router.post("/", response_model=EmailCreateResponse, status_code=status.HTTP_201_CREATED)
def create_email(
    payload: CreateEmail,
    session: Session = Depends(get_db_session),
    x_signature: str = Header(...),
):
    base_data = payload.dict(
        exclude={
            "from_address",
            "to_addresse",
            "cc_addresse",
            "attachments",
        }
    )
    verifySignature(base_data["body"].encode("utf-8"), x_signature)
    
    processTriggEmail.process(base_data, session)
    return {"ok": True}
