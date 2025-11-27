from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship, Session, select
from sqlalchemy import Column, JSON  # from SQLAlchemy, not sqlmodel
from datetime import datetime


prefix = {
    "Person": "PER",
    "ServiceLine": "SL",
    "Opportunity": "OPP",
    "Account": "ACC",
    "Staffing": "STF",
    "Attachment": "ATT",
    "Region": "REG",
    "Country": "CNT",
    "Contact": "CON",
    "Event": "EVT",
}


def generate_id(model_name: str, session: Session) -> str:
    prefix_str = prefix.get(model_name, "GEN")
    model_cls = globals()[model_name]
    existing_ids = session.exec(select(model_cls.id)).all()
    existing_numbers = [
        int(id_.split("-")[1])
        for id_ in existing_ids
        if id_ and id_.startswith(prefix_str)
    ]
    next_number = max(existing_numbers, default=0) + 1
    return f"{prefix_str}-{next_number:04d}"


class Person(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    first_name: str
    last_name: str
    gender: str
    email: str
    phone: str

    # reverse: one person can be responsible for many servicelines
    servicelines: Optional["ServiceLine"] = Relationship(back_populates="person_rel")


class ServiceLine(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    name: str
    shortname: str
    # FK to person table
    responsible: str = Field(foreign_key="person.id")

    person_rel: Optional[Person] = Relationship(back_populates="servicelines")
    opportunities: List["Opportunity"] = Relationship(back_populates="serviceline")
    staffings: List["Staffing"] = Relationship(back_populates="serviceline_rel")


class Account(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    companyid: str
    name: str

    servicelines: List[str] = Field(
        default_factory=list,
        sa_column=Column(JSON),
    )
    tags: List[str] = Field(
        default_factory=list,
        sa_column=Column(JSON),
    )

    opportunities: List["Opportunity"] = Relationship(back_populates="account")
    staffings: List["Staffing"] = Relationship(back_populates="account_rel")


class Opportunity(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    name: str

    serviceline_id: str = Field(foreign_key="serviceline.id")
    accountid: str = Field(foreign_key="account.id")

    amount: float
    stage: str
    currency: str
    probability: float
    expectedDate: str
    owner: str
    source: str
    nextStep: str
    lossReason: str
    notes: str

    attachment_ids: List[str] = Field(
        default_factory=list,
        sa_column=Column(JSON),
    )

    createdAt: str
    updatedAt: str

    serviceline: List[ServiceLine] = Relationship(back_populates="opportunities")
    account: Optional[Account] = Relationship(back_populates="opportunities")
    attachments: List["Attachment"] = Relationship(back_populates="opportunity")
    staffings: List["Staffing"] = Relationship(back_populates="opportunity_rel")


class Attachment(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    filename: str
    url: str
    uploadedAt: str

    opportunityid: str = Field(foreign_key="opportunity.id")
    opportunity: Optional[Opportunity] = Relationship(back_populates="attachments")


class Staffing(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)

    opportunityid: str = Field(foreign_key="opportunity.id")
    accountid: str = Field(foreign_key="account.id")
    servicelineid: str = Field(foreign_key="serviceline.id")

    profile: str
    tcv: float
    fy: float
    status: str

    opportunity_rel: Optional[Opportunity] = Relationship(back_populates="staffings")
    account_rel: Optional[Account] = Relationship(back_populates="staffings")
    serviceline_rel: Optional[ServiceLine] = Relationship(back_populates="staffings")

class Region(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    region_name: str

    # one region has many countries
    countries: List["Country"] = Relationship(back_populates="region")


class Country(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    name: str

    region_id: str = Field(foreign_key="region.id")
    region: Optional[Region] = Relationship(back_populates="countries")


# ---------- Contact ----------

class Contact(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)

    person: str = Field(foreign_key="person.id")
    location: Optional[str] = None
    status: Optional[str] = None
    responded: bool = False
    response_type: List[str] = Field(
        default_factory=list,
        sa_column=Column(JSON),
    )
    score: Optional[int] = None

    redirect_to_contact: Optional[str] = Field(default=None, foreign_key="contact.id")
    tags: List[str] = Field(default_factory=list, sa_column=Column(JSON))

    created_at: datetime
    updated_at: datetime

    # relations
    person_rel: Optional[Person] = Relationship()
    redirect_to_contact_rel: Optional["Contact"] = Relationship(
        sa_relationship_kwargs=dict(remote_side="Contact.id")
    )


# ---------- Event ----------

class Event(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)

    title: str
    type: str  # e.g. "insight" | "alert"

    account: Optional[str] = Field(default=None, foreign_key="account.id")
    service_line: Optional[str] = Field(default=None, foreign_key="serviceline.id")
    opportunity: Optional[str] = Field(default=None, foreign_key="opportunity.id")

    status: str
    severity: Optional[str] = None
    message: Optional[str] = None

    created_at: datetime
    updated_at: datetime

    # relations (optional, but handy)
    account_rel: Optional[Account] = Relationship()
    service_line_rel: Optional[ServiceLine] = Relationship()
    opportunity_rel: Optional[Opportunity] = Relationship()