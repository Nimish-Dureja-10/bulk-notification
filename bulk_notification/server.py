from fastapi import FastAPI, HTTPException, Form, UploadFile, File
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
import uvicorn
from concurrent.futures import ThreadPoolExecutor

from user_service import fetch_users, split_users
from sender import send_email, send_whatsapp
from utils import chunks
from config import EMAIL_BATCH_SIZE, WHATSAPP_BATCH_SIZE
from logger import log

app = FastAPI()

class FetchRequest(BaseModel):
    country: Optional[str] = None
    limit: Optional[int] = None

@app.post("/api/fetch_users")
def api_fetch_users(req: FetchRequest):
    try:
        users = fetch_users(req.country, limit=req.limit)
        emails, phones = split_users(users)
        return {
            "total": len(users),
            "emails": len(emails),
            "phones": len(phones)
        }
    except Exception as e:
        import traceback
        error_msg = traceback.format_exc()
        print("API Error:", error_msg)
        raise HTTPException(status_code=500, detail=str(e))

def process_notifications(users, subject, email_body, wa_body, image_url, file_bytes=None, file_name=None, file_content_type=None):
    emails, phones = split_users(users)
    
    for batch in chunks(emails, EMAIL_BATCH_SIZE):
        for u in batch:
            ok, res = send_email(u["email"], subject, email_body, image_url, file_bytes, file_name, file_content_type)
            log("success.log" if ok else "failed.log", f"EMAIL|{u['email']}|{res}")
            
    for batch in chunks(phones, WHATSAPP_BATCH_SIZE):
        for u in batch:
            ok, res = send_whatsapp(u["phone"], wa_body, image_url, file_bytes, file_name, file_content_type)
            log("success.log" if ok else "failed.log", f"PHONE|{u['phone']}|{res}")

@app.post("/api/send_notifications")
def api_send_notifications(
    country: Optional[str] = Form(None),
    limit: Optional[int] = Form(None),
    subject: str = Form(...),
    email_body: str = Form(...),
    wa_body: str = Form(...),
    image_url: Optional[str] = Form(None),
    image_file: Optional[UploadFile] = File(None)
):
    users = fetch_users(country, limit=limit)
    if not users:
        raise HTTPException(status_code=400, detail="No users found to send notifications to.")
    
    file_bytes = None
    file_name = None
    file_content_type = None
    if image_file:
        file_bytes = image_file.file.read()
        file_name = image_file.filename
        file_content_type = image_file.content_type
    
    # Run process_notifications in background thread to not block the request
    executor = ThreadPoolExecutor(max_workers=1)
    executor.submit(process_notifications, users, subject, email_body, wa_body, image_url, file_bytes, file_name, file_content_type)
    
    return {"message": "Notifications sending started in the background.", "users": len(users)}

app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
