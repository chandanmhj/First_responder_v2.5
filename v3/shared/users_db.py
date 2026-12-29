import hashlib
import secrets
from shared.store import init_db, read, write


def path(username):
    return 'accounts/' + hashlib.sha256(username.encode()).hexdigest() + '.json'


async def create_user(username, password_hash):
    # JWT subjects are strings. Keep the numeric ID for the V3 response schema.
    uid = secrets.randbits(128)
    await write(path(username), dict(id=uid, username=username, password_hash=password_hash))
    return uid


async def get_user_by_username(username):
    return await read(path(username))
