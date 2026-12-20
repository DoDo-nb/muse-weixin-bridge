"""用法：python3 reply.py <to_user_id> <context_token或-> <文本>"""
import json, pathlib, sys, ilink
base = pathlib.Path(__file__).parent
cred = json.loads((base/'credentials.json').read_text())
if cred.get('baseurl'):
    ilink.BASE = cred['baseurl'].rstrip('/')
to, ctx, text = sys.argv[1], sys.argv[2], sys.argv[3]
print(ilink.send_text(cred['bot_token'], to, text, None if ctx == '-' else ctx))
