"""微信 iLink Bot API 客户端（基于腾讯 openclaw-weixin 公开协议文档）。"""
import base64, json, random, urllib.request, urllib.parse, uuid

BASE = "https://ilinkai.weixin.qq.com"
VERSION = "3.0.1/muse-weixin-bridge-1.0.0"

def headers(auth=False, token=None):
    h = {"Content-Type": "application/json",
         "AuthorizationType": "ilink_bot_token",
         "X-WECHAT-UIN": base64.b64encode(str(random.getrandbits(32)).encode()).decode(),
         "iLink-App-Id": "bot",
         "iLink-App-ClientVersion": str((3 << 16) | (0 << 8) | 1)}
    if auth and token:
        h["Authorization"] = f"Bearer {token}"
    return h

def post(path, body, token=None, timeout=40):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode(),
                                 headers=headers(auth=bool(token), token=token), method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read() or b"{}")

def get(path, timeout=40):
    h = {"iLink-App-Id": "bot", "iLink-App-ClientVersion": str((3 << 16) | 1)}
    req = urllib.request.Request(BASE + path, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read() or b"{}")

def base_info():
    return {"channel_version": VERSION, "bot_agent": "MuseWeixinBridge/1.0.0"}

def fetch_qrcode():
    return post("/ilink/bot/get_bot_qrcode?bot_type=3", {"local_token_list": []})

def qrcode_status(qrcode):
    return get("/ilink/bot/get_qrcode_status?qrcode=" + urllib.parse.quote(qrcode))

def get_updates(token, buf=""):
    return post("/ilink/bot/getupdates",
                {"get_updates_buf": buf, "base_info": base_info()}, token=token, timeout=45)

def send_text(token, to_user_id, text, context_token=None):
    msg = {"from_user_id": "", "to_user_id": to_user_id,
           "client_id": uuid.uuid4().hex, "message_type": 2, "message_state": 2,
           "item_list": [{"type": 1, "text_item": {"text": text}}]}
    if context_token:
        msg["context_token"] = context_token
    return post("/ilink/bot/sendmessage", {"msg": msg, "base_info": base_info()}, token=token)

def get_config(token, user_id, context_token=None):
    body = {"ilink_user_id": user_id, "base_info": base_info()}
    if context_token:
        body["context_token"] = context_token
    return post("/ilink/bot/getconfig", body, token=token)

def send_typing(token, user_id, ticket, status=1):
    return post("/ilink/bot/sendtyping",
                {"ilink_user_id": user_id, "typing_ticket": ticket,
                 "status": status, "base_info": base_info()}, token=token)
