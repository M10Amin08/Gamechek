import os

db_config = {
    'user': os.environ.get('db_user'),
    'password': os.environ.get('db_password'),
    'host': os.environ.get('db_host'),
    'database': os.environ.get('database_name')
}

bot_token = os.environ.get('bot_token')
api_key = os.environ.get('api_key')
support_cid = int(os.environ.get('support_cid'))
