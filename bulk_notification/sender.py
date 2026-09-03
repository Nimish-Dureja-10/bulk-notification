import requests
from config import *
import uuid

# Helper to upload media to Turn API (using standard v1/media approach)
def _upload_media(file_bytes, content_type):
    if DRY_RUN: return "DRY_RUN_MEDIA_ID"
    # Assuming Turn API uses the /v1/media endpoint derived from TURN_BASE_URL (which usually ends in /v1/messages)
    media_url = TURN_BASE_URL.rsplit('/', 1)[0] + '/media'
    headers = {
        "Authorization": f"Bearer {TURN_API_KEY}",
        "Content-Type": content_type
    }
    r = requests.post(media_url, headers=headers, data=file_bytes, timeout=30)
    if r.ok:
        json_resp = r.json()
        return json_resp.get("media", [{}])[0].get("id") or json_resp.get("id")
    return None

def send_email(to, subject, body, image_url=None, file_bytes=None, file_name=None, file_content_type=None):
    if DRY_RUN: return True,"DRY_RUN"
    
    data = {"from": MAIL_FROM, "to": to, "subject": subject}
    files = []
    
    has_image = image_url or file_bytes
    html_body = body.replace('\n', '<br>')
    text_body = body

    if has_image:
        if file_bytes:
            # Generate CID
            cid = file_name or f"image_{uuid.uuid4().hex[:8]}.png"
            if '[IMAGE]' in html_body:
                html_body = html_body.replace('[IMAGE]', f'<br><img src="cid:{cid}" style="max-width:100%;"><br>')
                text_body = text_body.replace('[IMAGE]', '\n\n[Attached Image]\n\n')
            else:
                html_body += f'<br><br><img src="cid:{cid}" style="max-width:100%;">'
                text_body += '\n\n[Attached Image]'
            
            files = [("inline", (cid, file_bytes, file_content_type or "image/png"))]
        elif image_url:
            if '[IMAGE]' in html_body:
                html_body = html_body.replace('[IMAGE]', f'<br><img src="{image_url}" style="max-width:100%;"><br>')
                text_body = text_body.replace('[IMAGE]', f'\n\n[Image: {image_url}]\n\n')
            else:
                html_body += f'<br><br><img src="{image_url}" style="max-width:100%;">'
                text_body += f'\n\n[Image: {image_url}]'

    data["html"] = html_body
    data["text"] = text_body

    r = requests.post(
        f"https://api.mailgun.net/v3/{MAILGUN_DOMAIN}/messages",
        auth=("api",MAILGUN_API_KEY),
        data=data,
        files=files if files else None,
        timeout=30
    )
    return r.ok, r.text

def send_whatsapp(phone, message, image_url=None, file_bytes=None, file_name=None, file_content_type=None):
    if DRY_RUN: return True,"DRY_RUN"
    
    headers={"Authorization":f"Bearer {TURN_API_KEY}","Content-Type":"application/json"}
    
    has_image = image_url or file_bytes
    
    if not has_image:
        payload = {"to":phone,"type":"text","text":{"body":message}}
        r = requests.post(TURN_BASE_URL,json=payload,headers=headers,timeout=30)
        return r.ok,r.text
        
    # Handling image
    media_id = None
    if file_bytes:
        media_id = _upload_media(file_bytes, file_content_type or "image/png")
        if not media_id and not DRY_RUN:
            return False, "Failed to upload media to Turn API"
    
    # Check if we should split the message
    if '[IMAGE]' in message:
        parts = message.split('[IMAGE]')
        text_before = parts[0].strip()
        text_after = "".join(parts[1:]).strip()
        
        # 1. Send text before
        if text_before:
            p1 = {"to":phone,"type":"text","text":{"body":text_before}}
            requests.post(TURN_BASE_URL,json=p1,headers=headers,timeout=30)
            
        # 2. Send image
        if file_bytes:
            p2 = {"to": phone, "type": "image", "image": {"id": media_id}}
        else:
            p2 = {"to": phone, "type": "image", "image": {"link": image_url}}
        requests.post(TURN_BASE_URL,json=p2,headers=headers,timeout=30)
        
        # 3. Send text after
        if text_after:
            p3 = {"to":phone,"type":"text","text":{"body":text_after}}
            r = requests.post(TURN_BASE_URL,json=p3,headers=headers,timeout=30)
            return r.ok, r.text
        
        return True, "Split messages sent"
        
    else:
        # Standard: Image with caption
        if file_bytes:
            payload = {"to": phone, "type": "image", "image": {"id": media_id, "caption": message}}
        else:
            payload = {"to": phone, "type": "image", "image": {"link": image_url, "caption": message}}
        r = requests.post(TURN_BASE_URL,json=payload,headers=headers,timeout=30)
        return r.ok, r.text
