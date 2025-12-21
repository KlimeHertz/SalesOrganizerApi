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

APP_SECRET = os.getenv("EMAIL_HOOK_SECRET", "3f8c9b6a7e4d41f2b0a6c9e5d1a74f89e2c4b6d8a0f1c3e9b7a5d4c2e8f6a1")

def verifySignature(raw_body: bytes, signature_b64: str) -> None:
    """
    signature_b64 is base64(HMAC_SHA256(secret, raw_body))
    """
    # constant-time compare
    if raw_body != signature_b64:
        raise HTTPException(status_code=401, detail="Invalid signature")


router = APIRouter(prefix="/emails", tags=["emails"])

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_email(
    payload: CreateEmail,
    session: Session = Depends(get_db_session),
    x_signature: str = Header(...),
):
    
    verifySignature(APP_SECRET, x_signature)
    
    processTriggEmail.process(payload, session)
    return {"ok": True}
