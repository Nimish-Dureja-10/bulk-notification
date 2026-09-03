
from dotenv import load_dotenv
import os
load_dotenv()

COSMOS_ENDPOINT=os.getenv("COSMOS_ENDPOINT")
COSMOS_KEY=os.getenv("COSMOS_KEY")
COSMOS_ENDPOINT_INDIA=os.getenv("COSMOS_ENDPOINT_INDIA", "https://sdaprofile-india.documents.azure.com:443/")
COSMOS_KEY_INDIA=os.getenv("COSMOS_KEY_INDIA", "vqSS81IiMnrrNZW4LhCUPBAUDAx1PDeIb4QOKqfr2PsC8CZ3eEeuJZCCd85nzfcp853yOYb2J5GAwi8QdAd1TA==")
DATABASE_NAME=os.getenv("DATABASE_NAME")
CONTAINER_NAME=os.getenv("CONTAINER_NAME")

MAILGUN_API_KEY=os.getenv("MAILGUN_API_KEY")
MAILGUN_DOMAIN=os.getenv("MAILGUN_DOMAIN")
MAIL_FROM=os.getenv("MAIL_FROM")

TURN_API_KEY=os.getenv("TURN_API_KEY")
TURN_BASE_URL=os.getenv("TURN_BASE_URL")

EMAIL_BATCH_SIZE=int(os.getenv("EMAIL_BATCH_SIZE","100"))
WHATSAPP_BATCH_SIZE=int(os.getenv("WHATSAPP_BATCH_SIZE","100"))
DRY_RUN=os.getenv("DRY_RUN","false").lower()=="true"
