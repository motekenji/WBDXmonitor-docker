#!/usr/bin/env python
# -*- coding: utf-8 -*-
# 钉钉机器人配置文件
# 请根据你的钉钉机器人设置修改以下配置

# 钉钉机器人Webhook地址
# 获取方式：在钉钉群中添加自定义机器人，复制生成的Webhook地址
# 格式：https://oapi.dingtalk.com/robot/send?access_token=xxxxxxxxxx
DINGTALK_WEBHOOK = 'https://oapi.dingtalk.com/robot/send?access_token=2f6f68d2ab294a86b31f2ca3f514297929fbfec69260644020dc4a1d19f5c21a'

# 钉钉机器人加签密钥（可选）
# 如果在创建机器人时选择了"加签"安全设置，请填写对应的密钥
# 如果没有使用加签，请设置为 None 或空字符串
DINGTALK_SECRET = None  # 或者填写你的密钥，如：'SEC1234567890abcdef...'

# 安全验证关键词
# 如果在创建机器人时选择了"自定义关键词"安全设置，消息中必须包含此关键词
# 默认设置为 'h'，你可以根据需要修改
SECURITY_KEYWORD = 'h'

# 使用说明：
# 1. 在钉钉群中添加自定义机器人
# 2. 复制生成的Webhook地址，替换上面的 YOUR_ACCESS_TOKEN
# 3. 如果使用了加签，请填写对应的密钥
# 4. 如果使用了自定义关键词，请确保 SECURITY_KEYWORD 与设置的关键词一致
# 5. 保存文件后，运行 start.py 即可使用钉钉机器人通知