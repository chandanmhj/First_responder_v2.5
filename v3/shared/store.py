"""Private V3 storage. Immutable per-record objects avoid shared local files."""
from datetime import datetime, timezone
import json
import os
import secrets
import httpx
from fastapi import HTTPException

BUCKET = 'first-responder-v3-private'
_ready = False


async def request(method, path, *, missing=False, **kwargs):
    key = os.environ['SUPABASE_SERVICE_ROLE_KEY']
    url = os.environ['SUPABASE_URL'].rstrip('/') + '/storage/v1/' + path
    headers = {'apikey': key, 'Authorization': 'Bearer ' + key, **kwargs.pop('headers', {})}
    async with httpx.AsyncClient(timeout=12) as client:
        response = await client.request(method, url, headers=headers, **kwargs)
    if response.is_success:
        return response
    try:
        error = response.json()
    except ValueError:
        error = {}
    if missing and (response.status_code == 404 or str(error.get('statusCode')) == '404'
                    or error.get('code') in ('NoSuchKey', 'NoSuchBucket')):
        return None
    if response.status_code == 409 or str(error.get('statusCode')) == '409':
        raise HTTPException(409, "Record already exists.")
    raise HTTPException(503, "Private storage unavailable.")


async def init_db():
    global _ready
    if _ready:
        return
    bucket = await request('GET', 'bucket/' + BUCKET, missing=True)
    if bucket is None:
        try:
            await request('POST', 'bucket', json={'id': BUCKET, 'name': BUCKET, 'public': False})
        except HTTPException as exc:
            if exc.status_code != 409:
                raise
        bucket = await request('GET', 'bucket/' + BUCKET)
    if bucket.json().get('public') is not False:
        raise HTTPException(503, "Expected a private bucket.")
    _ready = True


async def read(path):
    await init_db()
    r = await request('GET', f'object/authenticated/{BUCKET}/{path}', missing=True)
    return r.json() if r is not None else None


async def write(path, row):
    await init_db()
    await request('POST', f'object/{BUCKET}/{path}', headers={'Content-Type':'application/json',
                  'x-upsert':'false', 'Cache-Control':'no-store'}, content=json.dumps(row).encode())


async def add(kind, session, **values):
    now = datetime.now(timezone.utc)
    uid = secrets.randbits(52)
    row = dict(values, id=uid, session_id=session, created_at=now.isoformat())
    await write(f'{kind}/{int(session)}/{now.strftime("%Y%m%d%H%M%S%f")}-{uid}.json', row)
    return row


async def paths(kind, session, limit=None):
    await init_db()
    prefix = f'{kind}/{int(session)}/'
    result = []
    while limit is None or len(result) < limit:
        size = min(100, limit - len(result)) if limit is not None else 100
        r = await request('POST', f'object/list/{BUCKET}', json=dict(prefix=prefix, limit=size,
                          offset=len(result), sortBy={'column':'name', 'order':'desc'}))
        rows = r.json()
        result.extend(prefix + item['name'] for item in rows)
        if len(rows) < size:
            break
    return result


async def history(kind, session, limit=50, day=None):
    import asyncio
    keys = await paths(kind, session, limit)
    if day:
        keys = [k for k in keys if k.split('/')[-1].startswith(day.replace('-', ''))]
    result = []
    for start in range(0, len(keys), 10):
        batch = await asyncio.gather(*(read(k) for k in keys[start:start+10]))
        result.extend(row for row in batch if row and row['session_id'] == session)
    return result


async def remove(keys):
    for i in range(0, len(keys), 100):
        await request('DELETE', f'object/{BUCKET}', json={'prefixes':keys[i:i+100]})
