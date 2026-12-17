from fastapi import FastAPI,HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse,FileResponse
from pydantic import BaseModel,HttpUrl
import sqlite3
import random
import string
app= FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
RESERVED_CODES = {"docs", "redoc", "openapi.json", "shorten"}
conn = sqlite3.connect("shortly.db",check_same_thread=False)
conn.execute("""
 CREATE TABLE IF NOT EXISTS links (
        code     TEXT PRIMARY KEY,
        long_url TEXT NOT NULL
    )""")
conn.execute("INSERT OR IGNORE INTO links (code, long_url) VALUES ('g', 'https://www.google.com')")
conn.execute("INSERT OR IGNORE INTO links (code, long_url) VALUES ('yt', 'https://www.youtube.com')")
conn.commit()

@app.get("/")
def home():
    return FileResponse("./static/index.html")
class ShortenRequest(BaseModel):
    code:str | None = None
    long_url:HttpUrl

@app.post("/shorten")
def shorten(req: ShortenRequest):
    if not req.code:
        letters = string.ascii_letters + string.digits
        req.code = "".join(random.choices(letters, k=6))
    if not req.code.isalnum() or len(req.code) > 20:
        raise HTTPException(status_code=400, detail="Code: only letters and numbers, max 20")
    if req.code in RESERVED_CODES:
        raise HTTPException(status_code=400, detail="This code is reserved")
    try:
        conn.execute("INSERT INTO links (code, long_url) VALUES (?, ?)", (req.code, str(req.long_url)))
        conn.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Code already taken")
    return {"shorten_url": f"http://localhost:8000/{req.code}"}

@app.get("/{code}")
def open_link(code: str):
    row=conn.execute("SELECT long_url FROM links WHERE code=?", (code,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Link not found")
    long_url=row[0]
    return RedirectResponse(url=long_url)

