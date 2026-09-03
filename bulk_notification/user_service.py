
import re
from cosmos_client import get_container, get_container_india
EMAIL=r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'
PHONE=r'^\+?\d+$'

def fetch_users(country=None, limit=None):
    try:
        target_container = get_container_india() if (country and country.upper() == "IN") else get_container()
        top_clause = f"TOP {limit}" if limit else ""
        if country:
            q = f"SELECT {top_clause} c.id, c.profileName AS name, c.profileEmail AS email FROM c WHERE c._table = 'appusers' AND IS_DEFINED(c.profileEmail) AND c.country = @country"
            params = [{"name": "@country", "value": country}]
            return list(target_container.query_items(query=q, parameters=params, enable_cross_partition_query=True))
        else:
            q = f"SELECT {top_clause} c.id, c.profileName AS name, c.profileEmail AS email FROM c WHERE c._table = 'appusers' AND IS_DEFINED(c.profileEmail)"
            return list(target_container.query_items(query=q, enable_cross_partition_query=True))
    except Exception as e:
        print(f"Cosmos DB Error: {e}")
        import os, json
        filepath = os.path.join(os.path.dirname(__file__), "fetched_users.json")
        if os.path.exists(filepath):
            print("Falling back to fetched_users.json for testing...")
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                if limit: return data[:limit]
                return data
        print("Fallback file not found at:", filepath)
        raise e

def split_users(users):
    emails=[]; phones=[]
    for u in users:
        v=str(u.get("email","")).strip()
        if re.match(EMAIL,v):
            emails.append({"id":u["id"],"name":u.get("name",""),"email":v})
        elif re.match(PHONE,v):
            phones.append({"id":u["id"],"name":u.get("name",""),"phone":v})
    return emails,phones
