
import requests
from config import *

def send_email(to,subject,body):
    if DRY_RUN: return True,"DRY_RUN"
    r=requests.post(
        f"https://api.mailgun.net/v3/{MAILGUN_DOMAIN}/messages",
        auth=("api",MAILGUN_API_KEY),
        data={"from":MAIL_FROM,"to":to,"subject":subject,"text":body},
        timeout=30
    )
    return r.ok,r.text

def send_whatsapp(phone,message):
    if DRY_RUN: return True,"DRY_RUN"
    headers={"Authorization":f"Bearer {TURN_API_KEY}","Content-Type":"application/json"}
    payload={"to":phone,"type":"text","text":{"body":message}}
    r=requests.post(TURN_BASE_URL,json=payload,headers=headers,timeout=30)
    return r.ok,r.text
