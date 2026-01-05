from typing import List, Optional
from sqlmodel import SQLModel
from datetime import date, datetime


# ---------- Person ----------

class PersonBase(SQLModel):
    first_name: str
    last_name: str
    gender: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    role: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class PersonCreate(PersonBase):
    country :str


class PersonUpdate(SQLModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    gender: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    country: str = None
    linkedin: Optional[str] = None
    role: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class PersonRead(PersonBase):
    id: str
    country_rel: Optional["CountryRead"] = None
    
class PersonAttachmentResponse(SQLModel):
    filename: str
    url: str

class PersonFilter(SQLModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    gender: Optional[str] = None
    role: Optional[str] = None
    country: Optional[str] = None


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
    person_rel: Optional[PersonRead] = None
    
class ServiceLineCreateResponse(ServiceLineCreate):
    id: str
    person_rel: Optional[PersonRead] = None

# ---------- Account ----------

class AccountBase(SQLModel):
    companyid: str
    name: str
    contactid : Optional[str] = None
    industry: Optional[str] = None
    servicelines: Optional[List[str]] = None
    tags: Optional[List[str]] = None


class AccountCreate(AccountBase):
    pass


class AccountUpdate(SQLModel):
    companyid: Optional[str] = None
    name: Optional[str] = None
    contactid : Optional[str] = None
    servicelines: Optional[List[str]] = None
    tags: Optional[List[str]] = None


class AccountRead(AccountBase):
    id: str
    company_rel: Optional["CompanyRead"] = None
    contact_rel: Optional["ContactRead"] = None
    servicelines_rel: List[ServiceLineRead] = []

class AccountFilter(SQLModel):
    name: Optional[str] = None
    industry: Optional[str] = None
    companyid: Optional[str] = None
    tags: Optional[List[str]] = None
    contactid: Optional[str] = None
    created_from: Optional[str] = None
    created_to: Optional[str] = None
    
class AccountFromCompanyConversion(SQLModel):
    is_existing_account: bool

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
    amount: float
    stage: str
    currency: str
    probability: float
    expectedDate: str
    source: str
    nextStep: str
    lossReason: str
    notes: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class OpportunityCreate(OpportunityBase):
    ownerid: Optional[str] = None
    attachments_rel: Optional[List[str]] = None
    accountid: Optional[str] = None
    serviceline_rel : List[str]


class OpportunityUpdate(SQLModel):
    name: Optional[str] = None
    amount: Optional[float] = None
    stage: Optional[str] = None
    currency: Optional[str] = None
    probability: Optional[float] = None
    expectedDate: Optional[str] = None
    source: Optional[str] = None
    nextStep: Optional[str] = None
    lossReason: Optional[str] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    person_rel: Optional[str] = None #1:M
    attachments_rel: Optional[List[str]] = None #M:N
    account_rel: Optional[str] = None #1:M
    serviceline_rel: Optional[List[str]] = None #M:N


class OpportunityRead(OpportunityBase):
    id: str
    
class OpportunityReadLike(SQLModel):
    id: str
    name: str
    
class OpportunityBulkDeleteRequest(SQLModel):
    ids: List[str]


# With relations (for GET with joins)
class OpportunityReadWithRelations(OpportunityRead):
    account_rel: Optional[AccountRead] = None
    serviceline_rel: Optional[List[ServiceLineRead]] = None
    attachments_rel: List[AttachmentRead] = []
    person_rel: Optional[PersonRead] = None
    
class OpportunityLikeRead(SQLModel):
    id: str
    name: str
    
class OpportunityFilter(SQLModel):
    source: Optional[str] = None
    account_id: Optional[str] = None
    serviceline_id: Optional[str] = None
    ownerId: Optional[str] = None
    created_from: Optional[datetime] = None
    created_to: Optional[datetime] = None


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
    
class StaffingFilter(SQLModel):
    account_id: Optional[str] = None
    opportunity_id: Optional[str] = None
    serviceline_id : Optional[str] = None
    status: Optional[str] = None
    profile: Optional[str] = None
    tcv_min: Optional[float] = None
    tcv_max: Optional[float] = None
    fy_min: Optional[float] = None
    fy_max: Optional[float] = None

class StaffingBulkDeleteRequest(SQLModel):
    ids: List[str]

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
    region: Optional[RegionRead] = None

# ---------- Contact ----------

class ContactBase(SQLModel):
    person: str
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
    person_rel: Optional[PersonRead] = None
    
class ContactAttachmentResponse(SQLModel):
    filename: str
    url: str

class ContactFilter(SQLModel):
    person: Optional[str] = None
    status: Optional[str] = None
    responded: Optional[bool] = None
    response_types: Optional[List[str]] = None
    score_from: Optional[int] = None
    score_to: Optional[int] = None
    tags: Optional[List[str]] = None
    
class ConctctFromPersonConversion(SQLModel):
    is_existing_contact: bool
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
    account_rel: Optional[AccountRead] = None
    service_line_rel: Optional[ServiceLineRead] = None
    opportunity_rel: Optional[OpportunityRead] = None
        

class EventFilter(SQLModel):
    account: Optional[str] = None
    service_line: Optional[str] = None
    opportunity: Optional[str] = None
    type: Optional[str] = None
    severity: Optional[str] = None
    status: Optional[str] = None
    created_from: Optional[date] = None
    created_to: Optional[date] = None

class EventBulkDeleteRequest(SQLModel):
    ids: List[str]

# ---------- BillingCard ----------

class BillingCardBase(SQLModel):
    service_line: str
    profile_name: str
    billing_profile: str
    region: str
    period: str
    monthly_billing: float
    daily_billing: float
    hourly_billing: float
    daily_billing_inf6: float
    hourly_billing_inf6: float
    created_at: datetime
    updated_at: datetime


class BillingCardCreate(BillingCardBase):
    pass


class BillingCardUpdate(SQLModel):
    service_line: Optional[str] = None
    profile_name: Optional[str] = None
    billing_profile: Optional[str] = None
    region: Optional[str] = None
    period: Optional[str] = None
    monthly_billing: Optional[float] = None
    daily_billing: Optional[float] = None
    hourly_billing: Optional[float] = None
    daily_billing_inf6: Optional[float] = None
    hourly_billing_inf6: Optional[float] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class BillingCardRead(BillingCardBase):
    id: str
    
    
# ---------- Task ----------
class TaskBase(SQLModel):
    title: str
    description: Optional[str] = None
    status: str
    account: Optional[str] = None
    opportunity: Optional[str] = None
    serviceline : Optional[str] = None
    due_date: Optional[datetime] = None
    assigned_to: Optional[str] = None
    previous_task : Optional[str] = None
    
class TaskCreate(TaskBase):
    pass

class TaskRead(TaskBase):
    id: str
    
    previoustask_rel: Optional["TaskRead"] = None
    assigned_to_rel: Optional[PersonRead] = None
    account_rel: Optional[AccountRead] = None  
    opportunity_rel: Optional[OpportunityRead] = None

class TaskUpdate(SQLModel):
    id: str
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    account: Optional[str] = None
    opportunity: Optional[str] = None
    serviceline : Optional[str] = None
    due_date: Optional[datetime] = None
    assigned_to: Optional[str] = None
    previous_task : Optional[str] = None
    
class TaskFilter(SQLModel):
    account: Optional[str] = None
    serviceline: Optional[str] = None
    opportunity: Optional[str] = None
    assigned_to: Optional[str] = None
    status: Optional[str] = None
    lowerDate: Optional[datetime] = None
    upperDate: Optional[datetime] = None
    title_contains: Optional[str] = None
    
class TaskBulkDeleteRequest(SQLModel):
    ids: List[str]
    
# ---------- Company Schemas ----------

class CompanyBase(SQLModel):
    contactid: Optional[str] = None
    name: str
    ice: Optional[str] = None
    regcom: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    countryid: Optional[str] = None
    location: Optional[str] = None
    url: Optional[str] = None
    role: Optional[str] = None


class CompanyCreate(CompanyBase):
    pass


class CompanyRead(CompanyBase):
    id: str
    created_at: datetime
    updated_at: datetime

    # Relations (optional – if you want to expose them)
    contact_rel: Optional["ContactRead"] = None
    country_rel: Optional["CountryRead"] = None


class CompanyUpdate(SQLModel):
    id: str
    contactid: Optional[str] = None
    name: Optional[str] = None
    ice: Optional[str] = None
    regcom: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    countryid: Optional[str] = None
    location: Optional[str] = None
    url: Optional[str] = None
    role: Optional[str] = None


class CompanyFilter(SQLModel):
    name: Optional[str] = None
    ice: Optional[str] = None
    regcom: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    countryid: Optional[str] = None
    location: Optional[str] = None
    role: Optional[str] = None
    contactid: Optional[str] = None

    created_from: Optional[datetime] = None
    created_to: Optional[datetime] = None


# ---------- Email Schemas ----------

class CreateEmail(SQLModel):
    messageid: str
    threadid: str
    subject: str
    date: str
    body: str
    from_address: str
    to_addresse: str
    cc_addresse: Optional[str] = None
    attachments: Optional[List[str]] = None
    
    
class EmailCreateResponse(CreateEmail):
    id: str
    
#---------- FlashCard Schemas ----------
class FlashCardBase(SQLModel):
    title: str
    content: str
    subject : str

class FlashCardCreate(FlashCardBase):
    pass

class FlashCardRead(FlashCardBase):
    id: str
    
class FlashCardBulkDelete(SQLModel):
    ids: List[str]

class FlashCardUpdate(SQLModel):
    title: Optional[str] = None
    content: Optional[str] = None
    
class FlashCardFilter(SQLModel):
    subject: str

class FlashCardAllSubjects(SQLModel):
    subjects: List[str]
    
#---------- Meetings Schemas ----------
class MeetingBase(SQLModel):
    accountid : Optional[str] = None
    opportunityid : Optional[str] = None
    contact: Optional[str] = None
    subject: str
    meeting_date: datetime
    
class MeetingCreate(MeetingBase):
    pass

class MeetingRead(MeetingBase):
    id: str