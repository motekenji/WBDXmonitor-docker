#!/usr/bin/env python
# -*- coding: utf-8 -*-
# Author    : B1ain
# Action    : 监控
# Desc      : 启动模块

import wbmonitor, bzmonitor, dymonitor, xhsmonitor
import requests
import ssl
import time
import hmac
import hashlib
import base64
import urllib.parse
from dingtalk_config import DINGTALK_WEBHOOK, DINGTALK_SECRET, SECURITY_KEYWORD

ssl._create_default_https_context = ssl._create_unverified_context

# 钉钉机器人通知函数
def notify_user(contents, summarys):
	try:
		# 构建消息内容，确保包含安全关键词
		message = f"{SECURITY_KEYWORD} {summarys}\n{contents}"
		
		# 如果设置了加签密钥，计算签名
		webhook_url = DINGTALK_WEBHOOK
		if DINGTALK_SECRET:
			timestamp = str(round(time.time() * 1000))
			secret_enc = DINGTALK_SECRET.encode('utf-8')
			string_to_sign = f'{timestamp}\n{DINGTALK_SECRET}'
			string_to_sign_enc = string_to_sign.encode('utf-8')
			hmac_code = hmac.new(secret_enc, string_to_sign_enc, digestmod=hashlib.sha256).digest()
			sign = urllib.parse.quote_plus(base64.b64encode(hmac_code))
			webhook_url = f'{DINGTALK_WEBHOOK}&timestamp={timestamp}&sign={sign}'
		
		# 构建钉钉消息格式
		data = {
			"msgtype": "text",
			"text": {
				"content": message
			}
		}
		
		headers = {
			'Content-Type': 'application/json'
		}
		
		response = requests.post(webhook_url, json=data, headers=headers)
		result = response.json()
		
		if result.get('errcode') == 0:
			print('[Info] 钉钉通知发送成功')
			return True
		else:
			print(f'[Error] 钉钉通知发送失败: {result.get("errmsg", "未知错误")}')
			return False
			
	except Exception as e:
		print(f'[Error] 钉钉通知发送异常: {e}')
		return False

def wbweixin(dicts):
	flag = True
	try:
		summarys = dicts['nickName'] + "发布新微博！\n"
		contents = "标题: "+dicts['text']+"\n"
		notify_user(contents, summarys)
	except Exception as e:
		print(e)
		flag = False
	return flag

def bzweixin(dicts):
	flag = True
	try:
		summarys = dicts['nickName'] + "B站更新了！\n"
		contents = "[B站]"
		notify_user(contents, summarys)
	except Exception as e:
		print(e)
		flag = False
	return flag

def dyweixin(dicts):
	flag = True
	try:
		summarys = dicts['nickName'] + "抖音更新了！\n"
		contents = "[抖音]"
		notify_user(contents, summarys)
	except Exception as e:
		print(e)
		flag = False
	return flag

def xhsweixin(dicts):
	flag = True
	try:
		summarys = dicts['nickName'] + "小红书更新了！\n"
		contents = "[小红书]"
		notify_user(contents, summarys)
	except Exception as e:
		print(e)
		flag = False
	return flag

def main():
	# 微博部分
	w = wbmonitor.WBMonitor()
	w.getWBInfo()
	with open('log/wbIds.txt', 'r') as f:
		text = f.read()
		if text == '':
			w.getWBQueue()
	try:
		newWB = w.startmonitor()
		if newWB is not None:
			print(wbweixin(newWB))#发送邮件成功则输出True
		print('微博部分运行成功')
	except:
		print('微博部分出现问题')

	# B站部分
	b = bzmonitor.bzMonitor()
	b.getBZUrl()
	with open('log/bilibili.txt', 'r') as f2:
		text = f2.read()
		if text == '':
			b.getBZQueue()
	try:
		newBZ = b.startbzmonitor()
		if newBZ is not None:
			print(bzweixin(newBZ))
		print('B站部分运行成功')
	except:
		print('B站部分出现问题')

	# 抖音部分
	d = dymonitor.dyMonitor()
	with open('log/douyin.txt', 'r') as f3:
		text = f3.read()
		if text == '':
			d.getDYQueue()
	try:
		newDY = d.startdymonitor()
		if newDY is not None:
			print(dyweixin(newDY))
		print('抖音部分运行成功')
	except:
		print('抖音部分出现问题')

	# 小红书部分
	x = xhsmonitor.xhsMonitor()
	try:
		with open('log/xiaohongshu.txt', 'r', encoding='utf-8') as f4:
			text = f4.read()
			if text == '':
				x.getXHSQueue()
	except UnicodeDecodeError:
		print('[Error] xiaohongshu.txt文件编码错误，尝试重新初始化')
		x.getXHSQueue()
	except FileNotFoundError:
		print('[Info] xiaohongshu.txt文件不存在，创建新文件')
		x.getXHSQueue()
	try:
		newXHS = x.startxhsmonitor()
		if newXHS is not None:
			print(xhsweixin(newXHS))
		print('小红书部分运行成功')
	except Exception as e:
		print(f'小红书部分出现问题: {e}')
		import traceback
		traceback.print_exc()

if __name__ == '__main__':
	main()
