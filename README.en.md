# muse-weixin-bridge

Chat with Muse inside WeChat. Built on Tencent's public iLink Bot protocol:
scan a QR code with your personal WeChat to bind, then long-polling receives
messages and the API sends replies. Text, images, voice transcripts, files
and videos supported, plus typing indicator, shortcut commands, a status
page, and self-healing guardians.

See SKILL.md for deployment details. Credentials (bot_token) stay in a local
600-permission file and must never be committed.
