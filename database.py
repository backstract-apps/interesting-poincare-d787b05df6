

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-67794c8269654aa8899ef80a0afa8d90-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE1OTg5MDUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjZjkxLWRiMDEtN2RjMC04YTRjLTFjMzRhNjBlNmRjZCJdfSwicnciOnsibnMiOlsiMDE5ZWNmOTEtZGIwMS03ZGMwLThhNGMtMWMzNGE2MGU2ZGNkIl19fSwicmlkIjoiM2NmY2JjYzEtZmJlZS00MTJhLWI0NGItOWJmZjkzZGQwZGU5In0.KxfSoGrRspX6T1PONArvJejJMaHFRxoj0AYdG01x8hCSZd-sicHsRvY3mAWsIgoQz84FkeGRKy4p2qFB_gcaDw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

