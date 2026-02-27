from sqlalchemy import create_engine 
from sqlalchemy.orm import sessionmaker

# TODO os.getenv

engine = create_engine("postgresql://username:password@db:5432/rats", echo=False)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()