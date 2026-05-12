

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-b492e00ca11d44f3967296f3f5bb4898-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzg1ODU2NzEsInAiOnsicm9hIjp7Im5zIjpbIjAxOWUxYmY3LThkMDEtNzNmMS05ZWQxLTM2ZTg2NDk2MjM2NCJdfSwicnciOnsibnMiOlsiMDE5ZTFiZjctOGQwMS03M2YxLTllZDEtMzZlODY0OTYyMzY0Il19fSwicmlkIjoiOWNiN2Q1MzEtMDM1Yy00NTc2LWFkNzUtNGU0YjJmNDZmMTY0In0.uKyM-GhCJsCI5ZeTGP62irdJ_r_q41qF8noHUne3VY8Nwan_NWvNsbe--zub4g2XRY33Xn28d0_8nL3C4GI_AQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

