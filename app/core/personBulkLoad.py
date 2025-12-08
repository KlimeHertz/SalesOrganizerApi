from ..models import Person, Country, generate_id
from sqlmodel import select
from sqlmodel import Session
import pandas as pd

class PersonBulkLoad:
    
    def __init__(self, db: Session):
        self.db = db
        self.start = True
        self.countryId = None
    
    def processFile(self, file_path: str):
        #process the excel file and bulk load persons
        df = pd.read_excel(file_path, names=['name', 'role', 'country'])
        for index, row in df.iterrows():
            CountryObj = self.db.exec(
                            select(Country).where(Country.name == row['country'])
                        ).first()
            
            print(f"CountryObj: {CountryObj.id}")
            try:
                first_name, last_name = row['name'].split(" ")[0], " ".join(row['name'].split(" ")[1:])
            except ValueError:
                first_name, last_name = row['name'], ""
                
            self.countryId = CountryObj.id if CountryObj else row['country']
            personObj = Person(
                id=generate_id("Person", self.db),
                first_name=first_name,
                last_name=last_name,
                role=row['role'],
                country=self.countryId
            )
            self.db.add(personObj)
        self.db.commit()