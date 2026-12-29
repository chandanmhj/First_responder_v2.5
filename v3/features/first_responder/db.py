from shared.store import init_db, add, history, paths, remove

MAX_HISTORY_TURNS = 10


async def add_turn(session_id, username, message, reply, scenario, step):
    await add('chat', session_id, username=username, message=message, reply=reply,
              scenario=scenario, step=step, is_emergency=scenario is not None)


async def get_history(session_id, limit=50):
    return await history('chat', session_id, min(100, max(1, limit)))


async def get_recent_messages(session_id, max_turns=MAX_HISTORY_TURNS):
    rows = await get_history(session_id, max_turns)
    return [{'role': role, 'content': row[key]} for row in reversed(rows)
            for role, key in [('user','message'),('assistant','reply')]]


async def clear_history(session_id):
    await remove(await paths('chat', session_id))
