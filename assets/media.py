"""微信媒体收发：CDN 下载解密 / 上传加密（AES-128-ECB，openssl 实现）。"""
import base64, hashlib, json, pathlib, secrets, subprocess, urllib.request, urllib.parse, uuid
import ilink

CDN = "https://novac2c.cdn.weixin.qq.com/c2c"

def aes_ecb(data: bytes, key: bytes, decrypt=False) -> bytes:
    cmd = ["openssl", "enc", "-aes-128-ecb", "-K", key.hex()] + (["-d"] if decrypt else [])
    r = subprocess.run(cmd, input=data, capture_output=True, check=True)
    return r.stdout

def decode_key(aes_key_b64: str) -> bytes:
    raw = base64.b64decode(aes_key_b64)
    if len(raw) == 16:
        return raw
    return bytes.fromhex(raw.decode())  # 32 位十六进制字符串

def download_media(item: dict, kind: str, dest_dir: pathlib.Path) -> pathlib.Path | None:
    """kind: image/voice/file/video。返回保存路径。"""
    sub = item.get(f"{kind}_item") or {}
    media = sub.get("media") or {}
    url = media.get("full_url")
    if not url and media.get("encrypt_query_param"):
        url = f"{CDN}/download?encrypted_query_param=" + urllib.parse.quote(media["encrypt_query_param"])
    if not url:
        return None
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=60).read()
    key = None
    if kind == "image" and sub.get("aeskey"):
        key = bytes.fromhex(sub["aeskey"])
    elif media.get("aes_key"):
        key = decode_key(media["aes_key"])
    if key:
        data = aes_ecb(data, key, decrypt=True)
    ext = {"image": ".jpg", "voice": ".silk", "video": ".mp4"}.get(kind, "")
    name = sub.get("file_name") or f"{kind}-{uuid.uuid4().hex[:8]}{ext}"
    dest_dir.mkdir(parents=True, exist_ok=True)
    p = dest_dir / name
    p.write_bytes(data)
    return p

def send_media(token, to_user_id, file_path, media_type, context_token=None):
    """media_type: 1图片 2视频 3文件。"""
    data = pathlib.Path(file_path).read_bytes()
    key = secrets.token_bytes(16)
    cipher = aes_ecb(data, key)
    filekey = uuid.uuid4().hex
    r = ilink.post("/ilink/bot/getuploadurl", {
        "filekey": filekey, "media_type": media_type, "to_user_id": to_user_id,
        "rawsize": len(data), "rawfilemd5": hashlib.md5(data).hexdigest(),
        "filesize": len(cipher), "no_need_thumb": True,
        "aeskey": key.hex(), "base_info": ilink.base_info()}, token=token)
    url = r.get("upload_full_url") or (
        f"{CDN}/upload?encrypted_query_param=" + urllib.parse.quote(r["upload_param"])
        + "&filekey=" + filekey)
    req = urllib.request.Request(url, data=cipher, method="POST",
                                 headers={"Content-Type": "application/octet-stream"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        enc_param = resp.headers.get("x-encrypted-param")
    if not enc_param:
        raise RuntimeError(f"上传失败：{r}")
    media_ref = {"encrypt_query_param": enc_param,
                 "aes_key": base64.b64encode(key.hex().encode()).decode(),
                 "encrypt_type": 1}
    item_type = {1: 2, 2: 5, 3: 4}[media_type]
    sub_key = {1: "image_item", 2: "video_item", 3: "file_item"}[media_type]
    sub = {"media": media_ref}
    if media_type == 1:
        sub["aeskey"] = key.hex(); sub["mid_size"] = len(cipher)
    elif media_type == 2:
        sub["video_size"] = len(cipher)
    else:
        sub["file_name"] = pathlib.Path(file_path).name; sub["len"] = str(len(data))
    msg = {"from_user_id": "", "to_user_id": to_user_id,
           "client_id": uuid.uuid4().hex, "message_type": 2, "message_state": 2,
           "item_list": [{"type": item_type, sub_key: sub}]}
    if context_token:
        msg["context_token"] = context_token
    return ilink.post("/ilink/bot/sendmessage",
                      {"msg": msg, "base_info": ilink.base_info()}, token=token)
