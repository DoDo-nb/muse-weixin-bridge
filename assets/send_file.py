"""用法：python3 send_file.py <to_user_id> <context_token或-> <文件路径> [1图片|2视频|3文件]"""
import json, pathlib, sys, ilink, media
base = pathlib.Path(__file__).parent
cred = json.loads((base/'credentials.json').read_text())
if cred.get('baseurl'):
    ilink.BASE = cred['baseurl'].rstrip('/')
to, ctx, path = sys.argv[1], sys.argv[2], sys.argv[3]
mt = int(sys.argv[4]) if len(sys.argv) > 4 else 3
print(media.send_media(cred['bot_token'], to, path, mt, None if ctx == '-' else ctx))
