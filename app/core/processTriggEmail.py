from ..models import Opportunity, Task, Event, Account, Person, ServiceLine, ServiceLineAccountLink,Email, generate_id
from ..schemas import CreateEmail
from sqlmodel import select
from sqlmodel import Session
from typing import Union
import datetime

class processTriggEmail:
    @staticmethod
    def process(email : CreateEmail, db: Session):
        errorMsg = ""
        try:
            if "task" in email.subject.lower():
                autoCreateFactory.create("Task", email.body, db)
            elif "event" in email.subject.lower():
                autoCreateFactory.create("Event", email.body, db)
            elif "account" in email.subject.lower():
                autoCreateFactory.create("Account", email.body, db)
            elif "opportunity" in email.subject.lower():
                autoCreateFactory.create("Opportunity", email.body, db)
            else:
                errorMsg = "No recognizable object type in subject"
        except Exception as e:
            errorMsg = f"Error processing email: {e}"
            
        base_data = email.dict(
        exclude={
            "from_address",
            "to_addresse",
            "cc_addresse",
            "attachments",
        }
    )   
        new_id = generate_id("Email", db)
        email = Email(id=new_id,
                    **base_data,
                    processerror=errorMsg)
        db.add(email)
        db.commit()
        db.refresh(email)
        return email
    

class autoCreateFactory:
    @staticmethod
    def create(object : str, EmailBody : str,  db: Session):
        bodyValues = autoCreateFactory.parseEmailBody(EmailBody)
        if object == "Task":
            new_id = generate_id("Task", db)
                    
            if bodyValues.get("Opportunity"):
                stmt = select(Opportunity).where(Opportunity.name == bodyValues.get("Opportunity"))
                opportunityObj = db.exec(stmt).first()
            
            if bodyValues.get("Account"):
                stmt = select(Account).where(Account.name == bodyValues.get("Account"))
                accountObj = db.exec(stmt).first()
                
            if bodyValues.get("Assigned To"):
                stmt = select(Person).where((Person.first_name + " " + Person.last_name).ilike(f"%{bodyValues.get('Assigned To')}%"))
                personObj = db.exec(stmt).first()
                
            if bodyValues.get("Service Line"):
                stmt = select(ServiceLine).where(ServiceLine.name == bodyValues.get("Service Line"))
                serviceLineObj = db.exec(stmt).first()
                
            taskObj = Task(
                id=new_id,
                title=bodyValues.get("title", "New Task"),
                description=bodyValues.get("description", "not provided"),
                status=bodyValues.get("status", "To Do"),
                due_date=datetime.datetime.strptime(bodyValues.get("due date", ""), "%d-%m-%Y") if bodyValues.get("due date") else datetime.datetime.now(),
                account=accountObj.id if bodyValues.get("account") and accountObj else None,
                opportunity=opportunityObj.id if bodyValues.get("opportunity") and opportunityObj else None,
                assigned_to=personObj.id if bodyValues.get("assigned to") and personObj else None,
                serviceline=serviceLineObj.id if bodyValues.get("service line") and serviceLineObj else None,
            )
            db.add(taskObj)
            db.commit()
            db.refresh(taskObj)
            return taskObj
        elif object == "Event":
            new_id = generate_id("Event", db)
            
            if bodyValues.get("Opportunity"):
                stmt = select(Opportunity).where(Opportunity.name == bodyValues.get("Opportunity"))
                opportunityObj = db.exec(stmt).first()
            
            if bodyValues.get("Service Line"):
                stmt = select(ServiceLine).where(ServiceLine.name == bodyValues.get("Service Line"))
                serviceLineObj = db.exec(stmt).first()
                
            if bodyValues.get("Account"):
                stmt = select(Account).where(Account.name == bodyValues.get("Account"))
                accountObj = db.exec(stmt).first()
                
            eventObj = Event(
                id=new_id,
                title=bodyValues.get("title", "New Event"),
                type=bodyValues.get("type", "insight"),
                account=accountObj.id if bodyValues.get("account") and accountObj else None,
                service_line=serviceLineObj.id if bodyValues.get("service line") and serviceLineObj else None,
                opportunity=opportunityObj.id if bodyValues.get("opportunity") and opportunityObj else None,
                status=bodyValues.get("status", "In Progress"),                
                severity=bodyValues.get("severity", "Medium"),
                message=bodyValues.get("message", "not provided"),
            )
            db.add(eventObj)
            db.commit()
            db.refresh(eventObj)
            return eventObj
        
        elif object == "Account":
            new_id = generate_id("Account", db)
            slids = []
            if bodyValues.get("account"):
                stmt = select(Account).where(Account.name == bodyValues.get("account"))
                accountObj = db.exec(stmt).first()
            
            if bodyValues.get("contact"):
                stmt = select(Person).where((Person.first_name + " " + Person.last_name).ilike(f"%{bodyValues.get('contact')}%"))
                personObj = db.exec(stmt).first()
            
            try:
                if bodyValues.get("service line"):
                    sls = bodyValues.get("service line").split(",")
                    for sl in sls:                        
                        stmt = select(ServiceLine).where(ServiceLine.name == sl.strip())
                        serviceLineObj = db.exec(stmt).first()
                        if serviceLineObj:
                            slids.append(serviceLineObj.id)
                            slAccountLink = ServiceLineAccountLink(
                                service_line_id=serviceLineObj.id,
                                account_id=new_id,
                            )
                            db.add(slAccountLink)
                            db.commit()
            except:
                raise ValueError("Error parsing service line")
                            
            accountObj = Account(
                id=new_id,
                companyid =bodyValues.get("companyid", "not provided"),
                name=bodyValues.get("account", "New Account"),
                contactid=personObj.id if bodyValues.get("contact") and personObj else None,
                industry=bodyValues.get("industry", "not provided"),
            )
            
            db.add(accountObj)
            db.commit()
            db.refresh(accountObj)
            return accountObj
        elif object == "Opportunity":
            new_id = generate_id("Opportunity", db)
            slids = []
            if bodyValues.get("account"):
                stmt = select(Account).where(Account.name == bodyValues.get("account"))
                accountObj = db.exec(stmt).first()
            
            if bodyValues.get("owner"):
                stmt = select(Person).where((Person.first_name + " " + Person.last_name).ilike(f"%{bodyValues.get('Owner')}%"))
                personObj = db.exec(stmt).first()
                
            if bodyValues.get("service line"):
                sls = bodyValues.get("service line").split(",")
                for sl in sls:                        
                    stmt = select(ServiceLine).where(ServiceLine.name == sl.strip())
                    serviceLineObj = db.exec(stmt).first()
                    if serviceLineObj:
                        slids.append(serviceLineObj.id)
                        slAccountLink = ServiceLineAccountLink(
                            service_line_id=serviceLineObj.id,
                            account_id=new_id,
                        )
                        db.add(slAccountLink)
                        db.commit()
                
            opportunityObj = Opportunity(
                id=new_id,
                name=bodyValues.get("name", "New Opportunity"),
                accountid=accountObj.id if bodyValues.get("account") and accountObj else None,
                ownerid=personObj.id if bodyValues.get("owner") and personObj else None,
                amount=float(bodyValues.get("amount", 0)),
                stage=bodyValues.get("stage", "Prospecting"),
                currency=bodyValues.get("currency", "MAD"),
                probability=int(bodyValues.get("probability", 0)),
                expectedDate=datetime.datetime.now(),
                source=bodyValues.get("source", ""),
                nextStep=bodyValues.get("next step", ""),
                lossReason=bodyValues.get("loss reason", ""),                
                notes=bodyValues.get("notes", "")
            )                                       
            
        else:
            return None
        
        
    @staticmethod
    def parseEmailBody(emailBody: str) -> Union[dict, None]:
        bodyLines = emailBody.split("\n")
        bodyValues = {}
        for line in bodyLines:
            # Safely handle lines without a ':' separator and avoid index errors
            key, sep, value = line.partition(":")
            if not sep:
                continue
            key = key.strip()
            value = value.strip()
            if key:
                bodyValues[key] = value
                
        return bodyValues
