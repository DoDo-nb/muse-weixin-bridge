# 微信桥接（muse-weixin-bridge）

通过腾讯 iLink Bot 公开协议，让 Muse 在微信里和用户本人聊天。
不需要 OpenClaw，不需要公众号/企业微信，个人微信扫码即可。

## 原理
1. `POST https://ilinkai.weixin.qq.com/ilink/bot/get_bot_qrcode?bot_type=3` 拿绑定二维码
2. 用户微信扫码确认，轮询 `get_qrcode_status` 拿 `bot_token`
3. 长轮询 `getupdates` 收消息（游标 `get_updates_buf` 持久化，重启不丢）
4. `sendmessage` 回复，必须带入站消息的 `context_token`
5. 媒体走 CDN + AES-128-ECB 加解密

## 文件
- `assets/ilink.py` — API 客户端（登录、收发、typing）
- `assets/media.py` — 图片/文件/视频下载解密与上传加密
- `assets/poller.py` — 常驻轮询，新消息写 `inbox.jsonl`
- `assets/reply.py` — 发文字：`reply.py <to> <context_token> <文本>`
- `assets/send_file.py` — 发媒体：`send_file.py <to> <context_token> <路径> <1图片|2视频|3文件>`

## 部署
1. 生成二维码给用户扫，确认后把 `bot_token` 等存 `credentials.json`（600 权限，绝不进聊天/仓库）
2. 启动 poller 常驻；守护任务每 2 分钟检查进程存活与 `inbox.jsonl` 新行
3. 处理新消息：解析 item_list（1文字/2图片/3语音转写/4文件/5视频），
   回复前先 sendTyping，回复带 context_token，处理完更新 processed 行数
4. 只回复用户本人；敏感诉求（花钱、删东西、对外发送、开放权限）先在主聊天确认

## 限制
- 仅单聊，无群聊；主动消息需上下文令牌，过期需用户先发一条
- 协议细节见腾讯 openclaw-weixin 仓库 docs/protocol_zh_CN.md
