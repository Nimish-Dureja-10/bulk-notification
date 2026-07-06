
from azure.cosmos import CosmosClient
from config import *

client=CosmosClient(COSMOS_ENDPOINT,COSMOS_KEY)
container=client.get_database_client(DATABASE_NAME).get_container_client(CONTAINER_NAME)
