from CONSTANT import ONLINE

from urllib.parse import quote_plus
MONGO_DATABASE = 'arc'
MONGO_PORT = 27017
if ONLINE:
    # MONGO_HOST = "127.0.0.1"
    # MONGO_URI = f"mongodb://{MONGO_HOST}:{MONGO_PORT}/{MONGO_DATABASE}?authSource=admin"
    MONGO_HOST = "61.153.191.212"
    MONGO_USERNAME = quote_plus("lyarc")
    MONGO_PASSWORD = quote_plus("LYARC!@#")
    MONGO_URI = f"mongodb://{MONGO_USERNAME}:{MONGO_PASSWORD}@{MONGO_HOST}:{MONGO_PORT}/{MONGO_DATABASE}?authSource=admin"
else:
    MONGO_HOST = "61.153.191.212"
    MONGO_USERNAME = quote_plus("lyarc")
    MONGO_PASSWORD = quote_plus("LYARC!@#")
    MONGO_URI = f"mongodb://{MONGO_USERNAME}:{MONGO_PASSWORD}@{MONGO_HOST}:{MONGO_PORT}/{MONGO_DATABASE}?authSource=admin"




