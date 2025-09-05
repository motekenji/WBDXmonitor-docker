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
		# 从配置文件读取微博UID列表
		self.uid = self.load_weibo_uids()
		self.dic = 'log/wbIds.txt'
	
	def load_weibo_uids(self):
		"""从配置文件加载微博UID列表"""
		try:
			# 尝试从backend目录读取配置文件
			config_path = os.path.join('backend', 'config.json')
			if not os.path.exists(config_path):
				# 如果不存在，尝试从当前目录的backend子目录
				config_path = os.path.join(os.path.dirname(__file__), 'backend', 'config.json')
			
			if os.path.exists(config_path):
				with open(config_path, 'r', encoding='utf-8') as f:
					config = json.load(f)
					weibo_uids = config.get('weibo_uids', [])
					print(f"[Debug] 从配置文件加载微博UID: {weibo_uids}")
					return weibo_uids
			else:
				print(f"[Debug] 配置文件不存在: {config_path}")
		except Exception as e:
			print(f"[Error] 加载配置文件失败: {e}")
		
		# 如果加载失败，使用默认UID列表
		default_uids = ['1927305954', '7347878145', '6512991534']
		print(f"[Debug] 使用默认微博UID: {default_uids}")
		return default_uids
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
			except Exception as e:
				self.echoMsg('Error', f'获取用户 {i} 信息时出错: {e}')

	# 收集已经发布动态的id
	def getWBQueue(self):
		self.itemIds = []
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
		with open(self.dic,'r', encoding='utf-8') as f:
			for line in f.readlines():
				line = line.strip('\n')
				itemIds.append(line)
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