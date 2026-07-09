"""Phase 4 — Async Python: All concepts in ~120 lines"""

import asyncio, time

# 1. Sync vs Async comparison
def sync_task(name, sec):
    time.sleep(sec); return f"{name} done"

async def async_task(name, sec):
    await asyncio.sleep(sec); return f"{name} done"  # non-blocking!

async def compare():
    # Sequential sync-style
    start = time.perf_counter()
    await async_task("A", 0.3); await async_task("B", 0.3); await async_task("C", 0.3)
    print(f"Sequential: {time.perf_counter()-start:.2f}s (~0.9s)")
    # Concurrent with gather
    start = time.perf_counter()
    results = await asyncio.gather(async_task("A",0.3), async_task("B",0.3), async_task("C",0.3))
    print(f"Concurrent: {time.perf_counter()-start:.2f}s (~0.3s), results={results}")

asyncio.run(compare())

# 2. Coroutines
async def greet(name): await asyncio.sleep(0.01); return f"Hello, {name}!"
async def demo_coro():
    result = await greet("Tridibesh")  # must await
    coro = greet("World")              # coroutine object without await
    print(f"Coroutine: {result}, awaited: {await coro}")
asyncio.run(demo_coro())

# 3. gather() — real-world concurrent fetching
async def fetch_user(uid):  await asyncio.sleep(0.2); return {"id": uid, "name": f"User_{uid}"}
async def fetch_posts(uid): await asyncio.sleep(0.3); return [{"title": f"Post by {uid}"}]
async def fetch_comments():  await asyncio.sleep(0.1); return [{"text": "Nice!"}]

async def demo_gather():
    start = time.perf_counter()
    user, posts, comments = await asyncio.gather(fetch_user(1), fetch_posts(1), fetch_comments())
    print(f"Gather: {time.perf_counter()-start:.2f}s — user={user['name']}, posts={len(posts)}")
asyncio.run(demo_gather())

# 4. Async Generator (FastAPI Depends pattern)
async def get_db():
    print("  Open DB session")
    try: yield {"connected": True}  # FastAPI gets this
    finally: print("  Close DB session")

async def demo_gen():
    gen = get_db()
    db = await gen.__anext__()
    print(f"  Using: {db}")
    try: await gen.__anext__()
    except StopAsyncIteration: pass
asyncio.run(demo_gen())

# 5. Timeout handling
async def slow_op(): await asyncio.sleep(5); return "Done"

async def demo_timeout():
    try: await asyncio.wait_for(slow_op(), timeout=0.5)
    except asyncio.TimeoutError: print("Timeout: operation cancelled after 0.5s")
asyncio.run(demo_timeout())

# 6. create_task — fire and forget
async def send_email(to):
    await asyncio.sleep(0.3); print(f"  Email sent to {to}")

async def demo_task():
    task = asyncio.create_task(send_email("user@example.com"))
    print("  Main continues immediately...")
    await task  # wait for completion
asyncio.run(demo_task())

# 7. Error handling in async
async def risky(url):
    await asyncio.sleep(0.1)
    if "error" in url: raise ConnectionError(f"Failed: {url}")
    return f"OK: {url}"

async def demo_errors():
    # gather with return_exceptions — doesn't crash
    results = await asyncio.gather(risky("good.com"), risky("error.com"), return_exceptions=True)
    for r in results:
        print(f"  {'❌ '+str(r)}" if isinstance(r, Exception) else f"  ✅ {r}")
asyncio.run(demo_errors())

# 8. Async iteration
async def fetch_pages(total):
    for p in range(1, total+1):
        await asyncio.sleep(0.05)
        yield {"page": p, "items": 10}

async def demo_iter():
    async for page in fetch_pages(3): print(f"  Page {page['page']}: {page['items']} items")
asyncio.run(demo_iter())

# 9. Semaphore (rate limiting)
async def limited_fetch(sem, url):
    async with sem:
        await asyncio.sleep(0.3); return f"Done: {url}"

async def demo_semaphore():
    sem = asyncio.Semaphore(2)  # max 2 concurrent
    start = time.perf_counter()
    results = await asyncio.gather(*[limited_fetch(sem, f"url/{i}") for i in range(4)])
    print(f"Semaphore(2): {len(results)} URLs in {time.perf_counter()-start:.2f}s (~0.6s)")
asyncio.run(demo_semaphore())

# 10. Real-world async service pattern (FastAPI style)
class UserService:
    _db = {1: "Alice", 2: "Bob"}
    async def get(self, uid): await asyncio.sleep(0.05); return self._db.get(uid)
    async def get_with_posts(self, uid):
        user, posts = await asyncio.gather(self.get(uid), self._fetch_posts(uid))
        return {"user": user, "posts": posts}
    async def _fetch_posts(self, uid): await asyncio.sleep(0.05); return ["Post1"]

async def demo_service():
    svc = UserService()
    print(f"User: {await svc.get(1)}")
    print(f"With posts: {await svc.get_with_posts(1)}")
asyncio.run(demo_service())

print("\n✅ All Async Python covered!")
