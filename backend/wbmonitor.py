#!/usr/bin/env python
# -*- coding: utf-8 -*-
# Author    : B1ain
# Action    : 微博
# Desc      : 微博主模块
# 添加新uid时，自行清空上一层里的微博id列表

import requests,json,sys,os

class WBMonitor():
	def __init__(self):
		self.reqHeaders = {
			'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64; rv:54.0) Gecko/20100101 Firefox/54.0',
			'Content-Type': 'application/x-www-form-urlencoded',
			'Referer': 'https://passport.weibo.cn/signin/login',
			'Connection': 'close',
			'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3'
		}
		# 从config.json读取微博UID配置
		try:
			with open('config.json', 'r', encoding='utf-8') as f:
				config = json.load(f)
				self.uid = config.get('weibo_uids', [])
		except (FileNotFoundError, json.JSONDecodeError):
			self.uid = []  # 如果配置文件不存在或格式错误，使用空列表# 这里添加关注人的uid(成果, 犬来八荒, 王冰冰)
		self.dic = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'log', 'wbIds.txt')
	# 获取访问连接
	def getWBInfo(self):
		self.weiboInfo = []
		for i in self.uid:
			userInfo = 'https://m.weibo.cn/api/container/getIndex?type=uid&value=%s'%(i)
			try:
				res = requests.get(userInfo,headers=self.reqHeaders)
				print(f"[Debug] 请求URL: {userInfo}")
				print(f"[Debug] 响应状态码: {res.status_code}")
				print(f"[Debug] 响应内容前200字符: {res.text[:200]}")
				
				if res.status_code == 200 and res.text.strip():
					json_data = res.json()
					if 'data' in json_data and 'tabsInfo' in json_data['data']:
						for j in json_data['data']['tabsInfo']['tabs']:
							if j['tab_type'] == 'weibo':
								self.weiboInfo.append('https://m.weibo.cn/api/container/getIndex?type=uid&value=%s&containerid=%s'%(i,j['containerid']))
					else:
						self.echoMsg('Error', f'用户 {i} 的API响应格式不正确')
				else:
					self.echoMsg('Error', f'用户 {i} 的API请求失败，状态码: {res.status_code}')
			except requests.exceptions.JSONDecodeError as e:
				self.echoMsg('Error', f'用户 {i} 的API响应不是有效的JSON: {e}')
				raise e  # 重新抛出异常
			except Exception as e:
				self.echoMsg('Error', f'获取用户 {i} 信息时出错: {e}')
				raise e  # 重新抛出异常

	# 收集已经发布动态的id
	def getWBQueue(self):
		self.itemIds = []
		
		# 确保目录和文件存在
		if not os.path.exists(self.dic):
			os.makedirs(os.path.dirname(self.dic), exist_ok=True)
			with open(self.dic, 'w', encoding='utf-8') as f:
				pass
			self.echoMsg('Info', f'创建微博ID文件: {self.dic}')
		
		for i in self.weiboInfo:
			try:
				res = requests.get(i,headers=self.reqHeaders)
				if res.status_code == 200 and res.text.strip():
					json_data = res.json()
					if 'data' in json_data and 'cards' in json_data['data']:
						with open(self.dic, 'a', encoding='utf-8') as f:
							for j in json_data['data']['cards']:
								if j['card_type'] == 9:
									f.write(j['mblog']['id']+'\n')
									self.itemIds.append(j['mblog']['id'])
					else:
						self.echoMsg('Error', '微博内容API响应格式不正确')
				else:
					self.echoMsg('Error', f'微博内容API请求失败，状态码: {res.status_code}')
			except Exception as e:
				self.echoMsg('Error', f'获取微博队列时出错: {e}')
		self.echoMsg('Info', '微博数目获取成功')
		self.echoMsg('Info', '目前有 %s 条微博' %len(self.itemIds))
	# 开始监控
	def startmonitor(self):
		# 获取微博相关内容，编辑邮件内容
		returnDict = {}
		itemIds = []
		
		# 检查文件是否存在，如果不存在则创建
		if not os.path.exists(self.dic):
			# 确保目录存在
			os.makedirs(os.path.dirname(self.dic), exist_ok=True)
			# 创建空文件
			with open(self.dic, 'w', encoding='utf-8') as f:
				pass
			self.echoMsg('Info', f'创建微博ID文件: {self.dic}')
		
		# 读取已有的微博ID
		try:
			with open(self.dic,'r', encoding='utf-8') as f:
				for line in f.readlines():
					line = line.strip('\n')
					if line:  # 忽略空行
						itemIds.append(line)
		except Exception as e:
			self.echoMsg('Error', f'读取微博ID文件失败: {e}')
			return None
		for i in self.weiboInfo:
			try:
				res = requests.get(i,headers=self.reqHeaders)
				if res.status_code == 200 and res.text.strip():
					json_data = res.json()
					if 'data' in json_data and 'cards' in json_data['data']:
						for j in json_data['data']['cards']:
							if j['card_type'] == 9:
								if str(j['mblog']['id']) not in itemIds:
									with open(self.dic,'a', encoding='utf-8') as f:
										f.write(j['mblog']['id']+'\n')
									self.echoMsg('Info','发微博啦!!!')
									self.echoMsg('Info','目前有 %s 条微博'%(len(itemIds)+1))
									returnDict['created_at'] = j['mblog']['created_at']
									returnDict['text'] = j['mblog']['text']
									returnDict['source'] = j['mblog']['source']
									returnDict['nickName'] = j['mblog']['user']['screen_name']
									return returnDict
					else:
						self.echoMsg('Error', '监控微博API响应格式不正确')
				else:
					self.echoMsg('Error', f'监控微博API请求失败，状态码: {res.status_code}')
			except Exception as e:
				self.echoMsg('Error', f'监控微博时出错: {e}')
				raise e  # 重新抛出异常，让上层捕获
	# 格式化输出
	def echoMsg(self, level, msg):
		if level == 'Info':
			print('[Info] %s'%msg)
		elif level == 'Error':
			print('[Error] %s'%msg)

# def main():
# 	wb = WBMonitor()
# 	wb.getWBInfo()
# 	wb.startmonitor()
#
# if __name__ == '__main__':
# 	main()