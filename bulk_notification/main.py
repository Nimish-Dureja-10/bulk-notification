
from tqdm import tqdm
from user_service import fetch_users,split_users
from sender import send_email,send_whatsapp
from utils import chunks
from config import EMAIL_BATCH_SIZE,WHATSAPP_BATCH_SIZE
from logger import log

def main():
    users=fetch_users()
    emails,phones=split_users(users)
    print(f"Users:{len(users)} Emails:{len(emails)} Phones:{len(phones)}")
    subject=input("Email subject: ")
    print("Enter email body. End with a blank line.")
    lines=[]
    while True:
        l=input()
        if l=="": break
        lines.append(l)
    email_body="\n".join(lines)
    print("Enter WhatsApp message. End with blank line.")
    lines=[]
    while True:
        l=input()
        if l=="": break
        lines.append(l)
    wa="\n".join(lines)
    if input("Send? (y/n): ").lower()!="y":
        return
    for batch in chunks(emails,EMAIL_BATCH_SIZE):
        for u in tqdm(batch,desc="Emails"):
            ok,res=send_email(u["email"],subject,email_body)
            log("success.log" if ok else "failed.log",f"EMAIL|{u['email']}|{res}")
    for batch in chunks(phones,WHATSAPP_BATCH_SIZE):
        for u in tqdm(batch,desc="WhatsApp"):
            ok,res=send_whatsapp(u["phone"],wa)
            log("success.log" if ok else "failed.log",f"PHONE|{u['phone']}|{res}")
    print("Done.")
if __name__=="__main__":
    main()
