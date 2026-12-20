"""微信消息轮询 v2：长轮询 getUpdates，去重、退避、状态统计。"""
import json, pathlib, time, urllib.request, ilink
base = pathlib.Path(__file__).parent
cred = json.loads((base/'credentials.json').read_text())
if cred.get('baseurl'):
    ilink.BASE = cred['baseurl'].rstrip('/')
buf_file = base/'sync-buf.txt'
buf = buf_file.read_text() if buf_file.exists() else ''
seen_file = base/'seen-ids.json'
seen = set(json.loads(seen_file.read_text())) if seen_file.exists() else set()
stats = {"started_at": int(time.time()), "received": 0, "last_msg_at": None, "errors": 0}
print('poller v2 start', flush=True)
backoff = 5
while True:
    try:
        r = ilink.get_updates(cred['bot_token'], buf)
        ret = r.get('ret')
        if ret not in (0, None):
            stats["errors"] += 1
            print('ret', ret, r.get('errmsg'), flush=True)
            time.sleep(3600 if ret == -14 else backoff)  # -14 会话暂停一小时
            continue
        backoff = 5
        if r.get('get_updates_buf'):
            buf = r['get_updates_buf']; buf_file.write_text(buf)
        for m in r.get('msgs') or []:
            mid = str(m.get('message_id'))
            if mid in seen:
                continue
            seen.add(mid)
            seen_file.write_text(json.dumps(sorted(seen)[-10000:]))
            with open(base/'inbox.jsonl', 'a') as f:
                f.write(json.dumps(m, ensure_ascii=False) + '\n')
            stats["received"] += 1
            stats["last_msg_at"] = int(time.time())
            print('msg from', m.get('from_user_id'), flush=True)
        stats["updated_at"] = int(time.time())
        (base/'stats.json').write_text(json.dumps(stats))
        try:  # 推送到状态页
            tok = (base/'status-token.txt').read_text().strip()
            req = urllib.request.Request('https://wx.bydd.cc.cd/push',
                data=json.dumps(stats).encode(), method='POST',
                headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'})
            urllib.request.urlopen(req, timeout=10).read()
        except Exception:
            pass
    except Exception as e:
        stats["errors"] += 1
        print('err', repr(e)[:200], flush=True)
        time.sleep(backoff)
        backoff = min(backoff * 2, 120)
