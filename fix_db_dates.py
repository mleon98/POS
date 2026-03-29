from sqlmodel import Session, create_engine, select
from models.schema import Sale
from datetime import timedelta
import os

engine = create_engine('sqlite:///database.db')

with Session(engine) as session:
    sales = session.exec(select(Sale)).all()
    updated_count = 0
    for s in sales:
        # Si la venta está en el futuro (UTC), la traemos al presente local
        if s.timestamp.year == 2026 and s.timestamp.month == 3 and s.timestamp.day == 28:
            s.timestamp = s.timestamp - timedelta(hours=3)
            session.add(s)
            updated_count += 1
    session.commit()
    print(f"Se corrigieron {updated_count} registros de venta.")
