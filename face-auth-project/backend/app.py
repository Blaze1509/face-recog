from fastapi import FastAPI, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import pickle

from db import SessionLocal, User
from utils import get_face_embedding, l2_distance

app = FastAPI(title="Face Auth API")

# CORS for local file:// frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

TOLERANCE = 0.6  # lower = stricter

# Dependency

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/register")
async def register(name: str = Form(...), file: UploadFile | None = None):
    if file is None:
        return {"status": "error", "message": "Image file required"}
    img_bytes = await file.read()
    emb, err = get_face_embedding(img_bytes)
    if emb is None:
        return {"status": "error", "message": err}

    db: Session = next(get_db())
    # Upsert behavior: if name exists, overwrite embedding
    existing = db.query(User).filter(User.name == name).first()
    blob = pickle.dumps(emb)
    if existing:
        existing.embedding = blob
    else:
        existing = User(name=name, embedding=blob)
        db.add(existing)
    db.commit()
    return {"status": "success", "message": f"User {name} registered/updated"}

@app.post("/login")
async def login(name: str = Form(...), file: UploadFile | None = None):
    if file is None:
        return {"status": "error", "message": "Image file required"}
    img_bytes = await file.read()
    emb, err = get_face_embedding(img_bytes)
    if emb is None:
        return {"status": "error", "message": err}

    db: Session = next(get_db())
    user = db.query(User).filter(User.name == name).first()
    if not user:
        return {"status": "error", "message": "User not found"}
    known = pickle.loads(user.embedding)
    dist = l2_distance(known, emb)
    if dist < TOLERANCE:
        return {"status": "success", "message": "Authentication successful"}
    else:
        return {"status": "error", "message": "Authentication failed"}

@app.post("/identify")
async def identify(file: UploadFile | None = None):
    if file is None:
        return {"status": "error", "message": "Image file required", "name": None, "distance": None}
    img_bytes = await file.read()
    emb, err = get_face_embedding(img_bytes)
    if emb is None:
        return {"status": "error", "message": err, "name": None, "distance": None}

    db: Session = next(get_db())
    users = db.query(User).all()
    if not users:
        return {"status": "error", "message": "No users enrolled", "name": None, "distance": None}

    best_name = None
    best_dist = 1e9
    for u in users:
        known = pickle.loads(u.embedding)
        d = l2_distance(known, emb)
        if d < best_dist:
            best_dist = d
            best_name = u.name

    if best_dist < TOLERANCE:
        return {"status": "success", "message": "Identified", "name": best_name, "distance": best_dist}
    else:
        return {"status": "error", "message": "Unknown person", "name": None, "distance": best_dist}

@app.get("/clients")
async def clients():
    db: Session = next(get_db())
    users = db.query(User).all()
    return {"count": len(users), "names": [u.name for u in users]}