from sqlmodel import Session, create_engine, select
from models.schema import Sale
import os

engine = create_engine('sqlite:///database.db')

with Session(engine) as session:
    sales = session.exec(select(Sale)).all()
    print(f"Total sales in DB: {len(sales)}")
    for s in sales:
        print(f"ID: {s.id}, TS: {s.timestamp}, Date: {s.timestamp.date()}")
