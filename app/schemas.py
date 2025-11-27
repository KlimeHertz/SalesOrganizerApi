from typing import List, Optional
from sqlmodel import SQLModel


# ---------- Person ----------

class PersonBase(SQLModel):
    first_name: str
    last_name: str
    gender: str
    email: str
    phone: str


class PersonCreate(PersonBase):
    pass


class PersonUpdate(SQLModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    gender: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class PersonRead(PersonBase):
    id: str


# ---------- ServiceLine ----------

class ServiceLineBase(SQLModel):
    name: str
    shortname: str
    responsible: str  # FK to Person.id


class ServiceLineCreate(ServiceLineBase):
    pass


class ServiceLineUpdate(SQLModel):
    name: Optional[str] = None
    shortname: Optional[str] = None
    responsible: Optional[str] = None


class ServiceLineRead(ServiceLineBase):
    id: str


# ---------- Account ----------

class AccountBase(SQLModel):
    companyid: str
    name: str
    servicelines: List[str] = []
    tags: List[str] = []


class AccountCreate(AccountBase):
    pass


class AccountUpdate(SQLModel):
    companyid: Optional[str] = None
    name: Optional[str] = None
    servicelines: Optional[List[str]] = None
    tags: Optional[List[str]] = None


class AccountRead(AccountBase):
    id: str


# ---------- Attachment ----------

class AttachmentBase(SQLModel):
    filename: str
    url: str
    uploadedAt: str
    opportunityid: str


class AttachmentCreate(AttachmentBase):
    pass


class AttachmentUpdate(SQLModel):
    filename: Optional[str] = None
    url: Optional[str] = None
    uploadedAt: Optional[str] = None
    opportunityid: Optional[str] = None


class AttachmentRead(SQLModel):
    id: str
    filename: str
    url: str
    uploadedAt: str
    opportunityid: str


# ---------- Opportunity ----------

class OpportunityBase(SQLModel):
    name: str
    serviceline_id: str
    accountid: str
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
    attachment_ids: List[str] = []
    createdAt: str
    updatedAt: str


class OpportunityCreate(OpportunityBase):
    pass


class OpportunityUpdate(SQLModel):
    name: Optional[str] = None
    serviceline_id: Optional[str] = None
    accountid: Optional[str] = None
    amount: Optional[float] = None
    stage: Optional[str] = None
    currency: Optional[str] = None
    probability: Optional[float] = None
    expectedDate: Optional[str] = None
    owner: Optional[str] = None
    source: Optional[str] = None
    nextStep: Optional[str] = None
    lossReason: Optional[str] = None
    notes: Optional[str] = None
    attachment_ids: Optional[List[str]] = None
    createdAt: Optional[str] = None
    updatedAt: Optional[str] = None


class OpportunityRead(OpportunityBase):
    id: str


# With relations (for GET with joins)
class OpportunityReadWithRelations(OpportunityRead):
    account: Optional[AccountRead] = None
    serviceline: Optional[ServiceLineRead] = None
    attachments: List[AttachmentRead] = []


# ---------- Staffing ----------

class StaffingBase(SQLModel):
    opportunityid: str
    accountid: str
    servicelineid: str
    profile: str
    tcv: float
    fy: float
    status: str


class StaffingCreate(StaffingBase):
    pass


class StaffingUpdate(SQLModel):
    opportunityid: Optional[str] = None
    accountid: Optional[str] = None
    servicelineid: Optional[str] = None
    profile: Optional[str] = None
    tcv: Optional[float] = None
    fy: Optional[float] = None
    status: Optional[str] = None


class StaffingRead(StaffingBase):
    id: str


class StaffingReadWithRelations(StaffingRead):
    opportunity_rel: Optional[OpportunityRead] = None
    account_rel: Optional[AccountRead] = None
    serviceline_rel: Optional[ServiceLineRead] = None

# ---------- Region ----------

class RegionBase(SQLModel):
    region_name: str


class RegionCreate(RegionBase):
    pass


class RegionUpdate(SQLModel):
    region_name: Optional[str] = None


class RegionRead(RegionBase):
    id: str


# ---------- Country ----------

class CountryBase(SQLModel):
    name: str
    region_id: str


class CountryCreate(CountryBase):
    pass


class CountryUpdate(SQLModel):
    name: Optional[str] = None
    region_id: Optional[str] = None


class CountryRead(CountryBase):
    id: str

from datetime import datetime

# ---------- Contact ----------

class ContactBase(SQLModel):
    person: str
    location: Optional[str] = None
    status: Optional[str] = None
    responded: bool = False
    response_type: List[str] = []
    score: Optional[int] = None
    redirect_to_contact: Optional[str] = None
    tags: List[str] = []
    created_at: datetime
    updated_at: datetime


class ContactCreate(ContactBase):
    pass


class ContactUpdate(SQLModel):
    person: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = None
    responded: Optional[bool] = None
    response_type: Optional[List[str]] = None
    score: Optional[int] = None
    redirect_to_contact: Optional[str] = None
    tags: Optional[List[str]] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ContactRead(ContactBase):
    id: str

# ---------- Event ----------

class EventBase(SQLModel):
    title: str
    type: str  # "insight" | "alert" or whatever enum you use
    account: Optional[str] = None
    service_line: Optional[str] = None
    opportunity: Optional[str] = None
    status: str
    severity: Optional[str] = None
    message: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class EventCreate(EventBase):
    pass


class EventUpdate(SQLModel):
    title: Optional[str] = None
    type: Optional[str] = None
    account: Optional[str] = None
    service_line: Optional[str] = None
    opportunity: Optional[str] = None
    status: Optional[str] = None
    severity: Optional[str] = None
    message: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class EventRead(EventBase):
    id: str
