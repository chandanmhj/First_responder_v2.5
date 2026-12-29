import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from features.auth.router import router as auth_router
from features.auth.router import startup as auth_startup
from features.first_responder.router import router as first_responder_router
from features.first_responder.router import startup as first_responder_startup
from features.hospital_selector.router import router as hospital_router
from features.hospital_selector.router import startup as hospital_startup
from features.nutriscan.router import router as nutriscan_router
from features.nutriscan.router import startup as nutriscan_startup
from shared.config import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Single unified startup point for every feature, called exactly once
    each, in a controlled sequence — deliberately NOT using the deprecated
    per-router @router.on_event("startup") pattern. With four routers each
    registering their own on_event handler, FastAPI's include_router()
    wraps each one in a recursive merged_lifespan context manager; verified
    empirically (via stack-trace instrumentation during development) that
    this can cause a handler to fire more than once for certain include
    orderings. A single explicit lifespan here removes that entire class of
    bug rather than working around the symptom.
    """
    await hospital_startup()
    yield


app = FastAPI(title="First Responder V3 API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(nutriscan_router)
app.include_router(first_responder_router)
app.include_router(hospital_router)

@app.get('/health')
async def health():
    return {'status':'ok','version':'3','source':'16777f5'}


@app.get('/health/ready')
async def ready():
    from features.first_responder.rag import ensure_ready
    ensure_ready()
    await hospital_startup()
    await auth_startup()
    return {'status':'ready','version':'3'}


if os.environ.get('VERCEL_ENV') == 'preview':
    @app.get('/health/preview')
    async def check_preview():
        import secrets
        import httpx
        from shared.store import read, write, remove
        key = 'checks/' + secrets.token_hex(12) + '.json'
        await write(key, {'test':True})
        try:
            data = await read(key)
        finally:
            await remove([key])
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get('https://api.groq.com/openai/v1/models',
                                 headers={'Authorization': 'Bearer '+settings.groq_api_key})
        models = {m['id'] for m in r.json().get('data', [])}
        return {'storage':data == {'test':True},'text':settings.groq_text_model in models,
                'vision':settings.groq_vision_model in models,'model_api':r.status_code}
