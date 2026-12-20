import sys
sys.path.insert(0, "assets")
import ilink, media

def test_headers():
    h = ilink.headers(auth=True, token="t")
    assert h["Authorization"] == "Bearer t"
    assert h["AuthorizationType"] == "ilink_bot_token"
    assert h["iLink-App-Id"] == "bot"

def test_base_info_version_format():
    v = ilink.base_info()["channel_version"]
    assert v.split("/")[0].count(".") == 2  # 前三段是插件版本号

def test_aes_roundtrip():
    key = bytes(range(16))
    data = "你好微信".encode()
    assert media.aes_ecb(media.aes_ecb(data, key), key, decrypt=True) == data

def test_decode_key_forms():
    import base64
    key = bytes(range(16))
    assert media.decode_key(base64.b64encode(key).decode()) == key
    assert media.decode_key(base64.b64encode(key.hex().encode()).decode()) == key

if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
