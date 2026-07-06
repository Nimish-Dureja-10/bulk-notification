
import re
from cosmos_client import container
EMAIL=r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'
PHONE=r'^\+?\d+$'

def fetch_users():
    q="SELECT c.id,c.name,c.email FROM c WHERE IS_DEFINED(c.email)"
    return list(container.query_items(query=q, enable_cross_partition_query=True))

def split_users(users):
    emails=[]; phones=[]
    for u in users:
        v=str(u.get("email","")).strip()
        if re.match(EMAIL,v):
            emails.append({"id":u["id"],"name":u.get("name",""),"email":v})
        elif re.match(PHONE,v):
            phones.append({"id":u["id"],"name":u.get("name",""),"phone":v})
    return emails,phones
