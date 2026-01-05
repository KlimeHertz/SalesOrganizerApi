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
    "BillingCard": "BIL",
    "Task": "TSK",
    "Company": "COM",
    "Email": "EML",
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
    country: str = Field(default=None, foreign_key="country.id")
    linkedin: Optional[str] = None
    role : Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    

    # reverse: one person can be responsible for many servicelines
    servicelines: Optional["ServiceLine"] = Relationship(back_populates="person_rel")
    country_rel: Optional["Country"] = Relationship(back_populates="people")
    meetings : List["Meetings"] = Relationship(back_populates="meetings", link_model="MeetingAttendeeLink")
    
class ServiceLineOpportunityLink(SQLModel, table=True):
    serviceline_id: Optional[str] = Field(
        default=None, foreign_key="serviceline.id", primary_key=True
    )
    opportunity_id: Optional[str] = Field(
        default=None, foreign_key="opportunity.id", primary_key=True
    )

class ServiceLineAccountLink(SQLModel, table=True):
    serviceline_id: Optional[str] = Field(
        default=None, foreign_key="serviceline.id", primary_key=True
    )
    account_id: Optional[str] = Field(
        default=None, foreign_key="account.id", primary_key=True
    )
    

class ServiceLine(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    name: str
    shortname: str

    responsible: str = Field(foreign_key="person.id")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    person_rel: Optional[Person] = Relationship(back_populates="servicelines")
    opportunity_rel: List["Opportunity"] = Relationship(back_populates="serviceline_rel", link_model=ServiceLineOpportunityLink)
    staffings_rel: List["Staffing"] = Relationship(back_populates="serviceline_rel")
    account_rel: List["Account"] = Relationship(back_populates="servicelines_rel", link_model=ServiceLineAccountLink)


class Account(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    companyid: Optional[str] = Field(default=None, foreign_key="company.id")
    name: str
    contactid : Optional[str] = Field(default=None, foreign_key="contact.id")
    industry: Optional[str] = None
    tags: List[str] = Field(
        default_factory=list,
        sa_column=Column(JSON),
    )
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    company_rel: Optional["Company"] = Relationship()
    contact_rel: Optional["Contact"] = Relationship()
    servicelines_rel: List[ServiceLine] = Relationship(back_populates="account_rel", link_model=ServiceLineAccountLink)
    opportunity_rel: List["Opportunity"] = Relationship(back_populates="account_rel")
    staffings_rel: List["Staffing"] = Relationship(back_populates="account_rel")
    
    
class AttachementOpportunityLink(SQLModel, table=True):
    attachment_id: Optional[str] = Field(
        default=None, foreign_key="attachment.id", primary_key=True
    )
    opportunity_id: Optional[str] = Field(
        default=None, foreign_key="opportunity.id", primary_key=True
    )
    
class StaffingOpportunityLink(SQLModel, table=True):
    staffing_id: Optional[str] = Field(
        default=None, foreign_key="staffing.id", primary_key=True
    )
    opportunity_id: Optional[str] = Field(
        default=None, foreign_key="opportunity.id", primary_key=True
    )


class Opportunity(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    name: str
    accountid: str = Field(foreign_key="account.id")
    amount: float
    stage: str
    currency: str
    probability: float
    expectedDate: str
    ownerid: str = Field(foreign_key="person.id")
    source: str
    nextStep: str
    lossReason: str
    notes: str
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    person_rel : Optional[Person] = Relationship()
    serviceline_rel: List[ServiceLine] = Relationship(back_populates="opportunity_rel", link_model=ServiceLineOpportunityLink)
    account_rel: Optional[Account] = Relationship(back_populates="opportunity_rel")
    attachments_rel: List["Attachment"] = Relationship(back_populates="opportunity_rel", link_model=AttachementOpportunityLink)
    staffings_rel: List["Staffing"] = Relationship(back_populates="opportunity_rel", link_model=StaffingOpportunityLink)
    



class Attachment(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    filename: str
    url: str
    opportunityid: Optional[str] = Field(foreign_key="opportunity.id")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    

    opportunity_rel: Optional[Opportunity] = Relationship(back_populates="attachments_rel")


class Staffing(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)

    opportunityid: str = Field(foreign_key="opportunity.id")
    accountid: str = Field(foreign_key="account.id")
    servicelineid: str = Field(foreign_key="serviceline.id")

    profile: str
    tcv: float
    fy: float
    status: str
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    opportunity_rel: Optional[Opportunity] = Relationship(back_populates="staffings_rel")
    account_rel: Optional[Account] = Relationship(back_populates="staffings_rel")
    serviceline_rel: Optional[ServiceLine] = Relationship(back_populates="staffings_rel")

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
    people: List[Person] = Relationship(back_populates="country_rel")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    company_rel: Optional["Company"] = Relationship(back_populates="country_rel")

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

    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    # relations
    person_rel: Optional[Person] = Relationship()
    redirect_to_contact_rel: Optional["Contact"] = Relationship(
        sa_relationship_kwargs=dict(remote_side="Contact.id")
    )
    company_rel : Optional["Company"] = Relationship(back_populates="contact_rel")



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

    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    # relations (optional, but handy)
    account_rel: Optional[Account] = Relationship()
    service_line_rel: Optional[ServiceLine] = Relationship()
    opportunity_rel: Optional[Opportunity] = Relationship()
    
    
#---------- BillingCard ----------

class BillingCard(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)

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

    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
#---------- Tasks ----------

class Task(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    title: str
    description: Optional[str] = None
    status: str
    account: Optional[str] = Field(default=None, foreign_key="account.id")
    opportunity: Optional[str] = Field(default=None, foreign_key="opportunity.id")
    serviceline : Optional[str] = Field(default=None, foreign_key="serviceline.id")
    due_date: Optional[datetime] = None
    assigned_to: Optional[str] = Field(default=None, foreign_key="person.id")
    previous_task : Optional[str] = Field(default=None, foreign_key="task.id")

    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    # relations
    previoustask_rel: Optional["Task"] = Relationship()
    assigned_to_rel: Optional[Person] = Relationship()
    account_rel: Optional[Account] = Relationship()
    opportunity_rel: Optional[Opportunity] = Relationship()
    
    
# ---------- Company ----------

class Company(SQLModel, table=True):
    id : str = Field(default=None, primary_key=True)
    contactid: str = Field(default=None, foreign_key="contact.id")
    name : str
    ice : Optional[str] = None
    regcom : Optional[str] = None
    phone : Optional[str] = None
    email : Optional[str] = None
    countryid : str = Field(default=None, foreign_key="country.id")
    location : Optional[str] = None
    url : Optional[str] = None
    role : Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    contact_rel: Optional[Contact] = Relationship(back_populates="company_rel")
    country_rel: Optional[Country] = Relationship(back_populates="company_rel")
    
    
#---------- Emails ----------

class Email(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    messageid: Optional[str] = None
    threadid: Optional[str] = None
    subject: Optional[str] = None
    body: Optional[str] = None
    processerror : Optional[str] = None
    sent_at: datetime = Field(default_factory=datetime.now)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
#---------- FlashCards ----------

class FlashCard(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    title: str
    content: str
    subject : str
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
#---------- Meetings -------------

class MeetingAttendeeLink(SQLModel, table=True):
    meeting_id: Optional[str] = Field(
        default=None, foreign_key="meetings.id", primary_key=True
    )
    person_id: Optional[str] = Field(
        default=None, foreign_key="person.id", primary_key=True
    )

class Meetings(SQLModel, table=True):
    id: str = Field(default=None, primary_key=True)
    accountid : Optional[str] = Field(default=None, foreign_key="account.id")
    opportunityid : Optional[str] = Field(default=None, foreign_key="opportunity.id")
    contact: Optional[str] = Field(default=None, foreign_key="contact.id")
    subject: str
    meeting_date: datetime
    notes: Optional[str] = None
    meeting_minutes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    account_rel: Optional[Account] = Relationship()
    opportunity_rel: Optional[Opportunity] = Relationship()
    contact_rel: Optional[Contact] = Relationship()
    attendees: List[Person] = Relationship(back_populates="meetings", link_model=MeetingAttendeeLink)
    