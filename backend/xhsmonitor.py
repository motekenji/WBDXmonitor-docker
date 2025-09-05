# https://www.xiaohongshu.com/user/profile/5ad2ede14eacab146f865fe9

#!/usr/bin/env python
# -*- coding: utf-8 -*-
# Author    : B1ain
# Action    : 小红书
# Desc      : 未登录状态下小红书个人简介页会返回最新的32条笔记,因此只存储这32条内容,若有新笔记加入则会触发判断

import requests, re, os, json

class xhsMonitor():
	def __init__(self, url=None, nickname=None):
		self.reqHeaders = {
			'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64; rv:54.0) Gecko/20100101 Firefox/54.0',
			'Content-Type': 'application/x-www-form-urlencoded',
			'Referer': 'https://space.bilibili.com/3345720/video',
			'Connection': 'close',
			'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3'
		}
		# 如果传入了URL和昵称参数，直接使用
		if url and nickname:
			self.xhsurl = url
			self.nickname = nickname
		else:
			# 从config.json读取小红书URL配置（向后兼容）
			try:
				with open('config.json', 'r', encoding='utf-8') as f:
					config = json.load(f)
					xiaohongshu_urls = config.get('xiaohongshu_urls', [])
					if xiaohongshu_urls:
						first_item = xiaohongshu_urls[0]
						if isinstance(first_item, dict):
							self.xhsurl = first_item.get('url', '')
							self.nickname = first_item.get('nickname', '狗子')
						else:
							self.xhsurl = first_item
							self.nickname = '狗子'
					else:
						self.xhsurl = ''
						self.nickname = '狗子'
			except (FileNotFoundError, json.JSONDecodeError, IndexError):
				self.xhsurl = ''
				self.nickname = '狗子'
		# 为每个URL创建独立的日志文件
		url_hash = str(hash(self.xhsurl))[-8:] if self.xhsurl else 'default'
		self.dic = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'log', f'xiaohongshu_{url_hash}.txt')
	# 日志为空时执行此函数,获取当前笔记标题
	def getXHSQueue(self):
		res = requests.get(self.xhsurl, headers=self.reqHeaders)
		content = re.findall(r'"displayTitle":"(.*?)"', res.text)
		with open(self.dic, 'a', encoding='utf-8') as f:
			for i in content:
				f.write(i +'\n')
		self.echoMsg('Info','笔记题目获取成功')
	# 监控函数
	def startxhsmonitor(self):
		returnDict = {} #获取视频相关内容
		xhs = []
		with open(self.dic, 'r', encoding='utf-8') as f:
			for line in f.readlines():
				line = line.strip('\n')
				xhs.append(line)
		res = requests.get(self.xhsurl, headers=self.reqHeaders)
		content = re.findall(r'"displayTitle":"(.*?)"', res.text)
		# 只比较两个数组的内容是否有变化,而不关心顺序
		if set(content) != set(xhs):
			# 清空原内容,重新写入,防止后期内容太多不好比较
			with open(self.dic, 'w', encoding='utf-8') as f:
				for i in content:
					f.write(i + '\n')
			self.echoMsg('Info', f'{self.nickname}小红书更新啦!!!')
			returnDict['nickName'] = self.nickname
			return returnDict
	# 格式化输出
	def echoMsg(self, level, msg):
		if level == 'Info':
			print('[Info] %s'%msg)
		elif level == 'Error':
			print('[Error] %s'%msg)

# def main():
# 	xhs = xhsMonitor()
# 	xhs.startxhsmonitor()
#
# if __name__ == '__main__':
# 	main()