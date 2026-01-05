from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from .db import create_db_and_tables
from .api.v1 import (
    persons,
    servicelines,
    accounts,
    attachments,
    opportunities,
    staffings,
    regions,
    countries,
    contacts,
    events,
    billingcards,
    tasks,
    companies,
    emails,
    flashcards,
)
from .core.logging_middleware import LoggingMiddleware
from .core.apikeymidware import ApiKeyMiddleware
from .core.config import settings

app = FastAPI(title="SalesOrganizer API", version="1.0.0")

origins = ["*"]  # adjust for your frontend(s)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

upload_dir = Path(settings.MEDIA_ROOT)
upload_dir.mkdir(parents=True, exist_ok=True)

app.mount(
    settings.MEDIA_URL,
    StaticFiles(directory=settings.MEDIA_ROOT),
    name="media",
)

app.add_middleware(ApiKeyMiddleware)
app.add_middleware(LoggingMiddleware, max_body_length=2000)

@app.on_event("startup")
def on_startup():
    create_db_and_tables(with_drop=False)


@app.get("/health")
def health():
    return {"status": "ok"}


# ...

app.include_router(persons.router)
app.include_router(servicelines.router)
app.include_router(accounts.router)
app.include_router(attachments.router)
app.include_router(opportunities.router)
app.include_router(staffings.router)
app.include_router(regions.router)
app.include_router(countries.router)
app.include_router(contacts.router)
app.include_router(events.router)
app.include_router(billingcards.router)
app.include_router(tasks.router)
app.include_router(companies.router)
app.include_router(emails.router)
app.include_router(flashcards.router)