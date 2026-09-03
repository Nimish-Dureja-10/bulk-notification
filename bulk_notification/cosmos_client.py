
from azure.cosmos import CosmosClient
from config import *

_client = None
_client_india = None

def get_container():
    global _client
    if not _client:
        _client = CosmosClient(COSMOS_ENDPOINT, COSMOS_KEY)
    return _client.get_database_client(DATABASE_NAME).get_container_client(CONTAINER_NAME)

def get_container_india():
    global _client_india
    if not _client_india:
        _client_india = CosmosClient(COSMOS_ENDPOINT_INDIA, COSMOS_KEY_INDIA)
    return _client_india.get_database_client(DATABASE_NAME).get_container_client(CONTAINER_NAME)

