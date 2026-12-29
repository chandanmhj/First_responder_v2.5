import json
from shared.store import init_db, add, history, paths, remove


async def insert_entry(session_id, username, meal_type, total_calories, total_protein_g, total_carbs_g,
                       total_fat_g, items, total_sugar_g=0., total_sodium_mg=0., total_fiber_g=0.):
    return await add('meals', session_id, username=username, meal_type=meal_type, items_json=json.dumps(items),
                     total_calories=total_calories, total_protein_g=total_protein_g, total_carbs_g=total_carbs_g,
                     total_fat_g=total_fat_g, total_sugar_g=total_sugar_g, total_sodium_mg=total_sodium_mg,
                     total_fiber_g=total_fiber_g)


async def get_history(session_id, limit=50):
    return await history('meals', session_id, min(100, max(1, limit)))


async def get_daily_summary(session_id, date_str):
    rows = await history('meals', session_id, None, date_str)
    fields = 'total_calories total_protein_g total_carbs_g total_fat_g total_sugar_g total_sodium_mg total_fiber_g'
    return dict({k: sum(r[k] for r in rows) for k in fields.split()}, entry_count=len(rows))


async def delete_entry(session_id, entry_id):
    keys = [k for k in await paths('meals', session_id) if k.endswith(f'-{entry_id}.json')]
    await remove(keys)
    return bool(keys)
