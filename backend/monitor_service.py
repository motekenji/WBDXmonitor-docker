#!/usr/bin/env python
# -*- coding: utf-8 -*-
# 监控服务模块
# 集成原有的监控功能到Flask应用中

import os
import sys
import time
import hmac
import hashlib
import base64
import urllib.parse
import requests
import ssl
import logging
from datetime import datetime

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入监控模块
import wbmonitor
import bzmonitor
import dymonitor
import xhsmonitor

ssl._create_default_https_context = ssl._create_unverified_context

class MonitorService:
    def __init__(self):
        self.logger = logging.getLogger('monitor_service')
        
        # 确保log目录存在
        self.log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'log')
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
    
    def notify_user(self, contents, summarys):
        """钉钉机器人通知函数"""
        try:
            # 动态加载钉钉配置
            config = self.load_dingtalk_config()
            webhook = config.get('webhook', '')
            secret = config.get('secret', '')
            keyword = config.get('keyword', '')
            
            if not webhook:
                self.logger.error('钉钉Webhook地址未配置')
                return False
            
            # 构建消息内容，确保包含安全关键词
            message = f"{keyword} {summarys}\n{contents}"
            
            # 如果设置了加签密钥，计算签名
            webhook_url = webhook
            if secret:
                timestamp = str(round(time.time() * 1000))
                secret_enc = secret.encode('utf-8')
                string_to_sign = f'{timestamp}\n{secret}'
                string_to_sign_enc = string_to_sign.encode('utf-8')
                hmac_code = hmac.new(secret_enc, string_to_sign_enc, digestmod=hashlib.sha256).digest()
                sign = urllib.parse.quote_plus(base64.b64encode(hmac_code))
                webhook_url = f'{webhook}&timestamp={timestamp}&sign={sign}'
            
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
                self.logger.info('钉钉通知发送成功')
                return True
            else:
                self.logger.error(f'钉钉通知发送失败: {result.get("errmsg", "未知错误")}')
                return False
                
        except Exception as e:
            self.logger.error(f'钉钉通知发送异常: {e}')
            return False
    
    def load_dingtalk_config(self):
        """动态加载钉钉配置"""
        try:
            # 使用与app.py相同的配置文件路径
            config_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dingtalk_config.py')
            
            if os.path.exists(config_file):
                # 动态导入配置文件
                import importlib.util
                spec = importlib.util.spec_from_file_location("dingtalk_config", config_file)
                config_module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(config_module)
                
                return {
                    'webhook': getattr(config_module, 'DINGTALK_WEBHOOK', ''),
                    'secret': getattr(config_module, 'DINGTALK_SECRET', ''),
                    'keyword': getattr(config_module, 'SECURITY_KEYWORD', '')
                }
        except Exception as e:
            self.logger.error(f"加载钉钉配置失败: {e}")
        
        return {
            'webhook': '',
            'secret': '',
            'keyword': ''
        }
    
    def wbweixin(self, dicts):
        """微博通知处理"""
        try:
            summarys = dicts['nickName'] + "发布新微博！\n"
            contents = "标题: " + dicts['text'] + "\n"
            return self.notify_user(contents, summarys)
        except Exception as e:
            self.logger.error(f'微博通知处理异常: {e}')
            return False
    
    def bzweixin(self, dicts):
        """B站通知处理"""
        try:
            summarys = dicts['nickName'] + "B站更新了！\n"
            contents = "[B站]"
            return self.notify_user(contents, summarys)
        except Exception as e:
            self.logger.error(f'B站通知处理异常: {e}')
            return False
    
    def dyweixin(self, dicts):
        """抖音通知处理"""
        try:
            summarys = dicts['nickName'] + "抖音更新了！\n"
            contents = "[抖音]"
            return self.notify_user(contents, summarys)
        except Exception as e:
            self.logger.error(f'抖音通知处理异常: {e}')
            return False
    
    def xhsweixin(self, dicts):
        """小红书通知处理"""
        try:
            summarys = dicts['nickName'] + "小红书更新了！\n"
            contents = "[小红书]"
            return self.notify_user(contents, summarys)
        except Exception as e:
            self.logger.error(f'小红书通知处理异常: {e}')
            return False
    
    def run_weibo_monitor(self):
        """运行微博监控"""
        try:
            w = wbmonitor.WBMonitor()
            w.getWBInfo()
            
            # 检查日志文件
            wb_log_file = os.path.join(self.log_dir, 'wbIds.txt')
            if not os.path.exists(wb_log_file) or os.path.getsize(wb_log_file) == 0:
                w.getWBQueue()
            
            newWB = w.startmonitor()
            if newWB is not None:
                result = self.wbweixin(newWB)
                self.logger.info(f'微博监控完成 - 发现新内容并发送通知')
                return {'status': 'success', 'data': newWB, 'message': '发现新内容'}
            
            self.logger.error('微博监控失败 - 获取不到内容')
            return {'status': 'failed', 'data': None, 'message': '获取不到内容，运行失败'}
            
        except Exception as e:
            self.logger.error(f'微博监控失败: {e}')
            return {'status': 'failed', 'data': None, 'message': str(e)}
    
    def run_bilibili_monitor(self):
        """运行B站监控"""
        try:
            b = bzmonitor.bzMonitor()
            b.getBZUrl()
            
            # 检查日志文件
            bz_log_file = os.path.join(self.log_dir, 'bilibili.txt')
            if not os.path.exists(bz_log_file) or os.path.getsize(bz_log_file) == 0:
                b.getBZQueue()
            
            newBZ = b.startbzmonitor()
            if newBZ is not None:
                result = self.bzweixin(newBZ)
                self.logger.info(f'B站监控完成 - 发现新内容并发送通知')
                return {'status': 'success', 'data': newBZ, 'message': '发现新内容'}
            
            self.logger.info('B站监控完成')
            return {'status': 'success', 'data': None, 'message': '无新内容'}
            
        except Exception as e:
            self.logger.error(f'B站监控失败: {e}')
            return {'status': 'failed', 'data': None, 'message': str(e)}
    
    def run_douyin_monitor(self):
        """运行抖音监控 - 支持多URL独立监控"""
        try:
            # 动态加载配置
            from app import load_config
            config = load_config()
            douyin_urls = config.get('douyin_urls', [])
            
            if not douyin_urls:
                self.logger.info('抖音监控完成 - 未配置监控URL')
                return {'status': 'success', 'data': None, 'message': '未配置监控URL'}
            
            results = []
            all_success = True
            
            # 为每个URL创建独立的监控实例
            for i, url_config in enumerate(douyin_urls):
                try:
                    # 兼容新旧格式
                    if isinstance(url_config, str):
                        url = url_config
                        nickname = '抖音用户'
                    else:
                        url = url_config.get('url', '')
                        nickname = url_config.get('nickname', '抖音用户')
                    
                    if not url:
                        continue
                    
                    self.logger.info(f'开始监控抖音用户: {nickname} ({url})')
                    
                    # 创建独立的监控实例
                    d = dymonitor.dyMonitor(url=url, nickname=nickname)
                    
                    # 为每个URL使用独立的日志文件
                    dy_log_file = os.path.join(self.log_dir, f'douyin_{i}.txt')
                    if not os.path.exists(dy_log_file) or os.path.getsize(dy_log_file) == 0:
                        d.getDYQueue()
                    
                    newDY = d.startdymonitor()
                    if newDY is not None:
                        result = self.dyweixin(newDY)
                        self.logger.info(f'抖音监控完成 - {nickname} 发现新内容并发送通知')
                        results.append({'url': url, 'nickname': nickname, 'status': 'new_content', 'data': newDY})
                    else:
                        self.logger.info(f'抖音监控完成 - {nickname} 无新内容')
                        results.append({'url': url, 'nickname': nickname, 'status': 'no_content', 'data': None})
                        
                except Exception as e:
                    self.logger.error(f'抖音监控失败 - {nickname}: {e}')
                    results.append({'url': url, 'nickname': nickname, 'status': 'failed', 'error': str(e)})
                    all_success = False
            
            if results:
                new_content_count = len([r for r in results if r['status'] == 'new_content'])
                if new_content_count > 0:
                    return {'status': 'success', 'data': results, 'message': f'发现 {new_content_count} 个新内容'}
                else:
                    return {'status': 'success', 'data': results, 'message': '无新内容'}
            else:
                return {'status': 'success', 'data': None, 'message': '无有效配置'}
            
        except Exception as e:
            self.logger.error(f'抖音监控失败: {e}')
            return {'status': 'failed', 'data': None, 'message': str(e)}
    
    def run_xiaohongshu_monitor(self):
        """运行小红书监控 - 支持多URL独立监控"""
        try:
            # 动态加载配置
            from app import load_config
            config = load_config()
            xiaohongshu_urls = config.get('xiaohongshu_urls', [])
            
            if not xiaohongshu_urls:
                self.logger.info('小红书监控完成 - 未配置监控URL')
                return {'status': 'success', 'data': None, 'message': '未配置监控URL'}
            
            results = []
            all_success = True
            
            # 为每个URL创建独立的监控实例
            for i, url_config in enumerate(xiaohongshu_urls):
                try:
                    # 兼容新旧格式
                    if isinstance(url_config, str):
                        url = url_config
                        nickname = '小红书用户'
                    else:
                        url = url_config.get('url', '')
                        nickname = url_config.get('nickname', '小红书用户')
                    
                    if not url:
                        continue
                    
                    self.logger.info(f'开始监控小红书用户: {nickname} ({url})')
                    
                    # 创建独立的监控实例
                    x = xhsmonitor.xhsMonitor(url=url, nickname=nickname)
                    
                    # 为每个URL使用独立的日志文件
                    xhs_log_file = os.path.join(self.log_dir, f'xiaohongshu_{i}.txt')
                    try:
                        if not os.path.exists(xhs_log_file) or os.path.getsize(xhs_log_file) == 0:
                            x.getXHSQueue()
                        else:
                            with open(xhs_log_file, 'r', encoding='utf-8') as f:
                                text = f.read()
                                if text == '':
                                    x.getXHSQueue()
                    except UnicodeDecodeError:
                        self.logger.error(f'小红书监控失败 - {nickname}: 文件编码错误')
                        x.getXHSQueue()
                    except FileNotFoundError:
                        x.getXHSQueue()
                    
                    newXHS = x.startxhsmonitor()
                    if newXHS is not None:
                        result = self.xhsweixin(newXHS)
                        self.logger.info(f'小红书监控完成 - {nickname} 发现新内容并发送通知')
                        results.append({'url': url, 'nickname': nickname, 'status': 'new_content', 'data': newXHS})
                    else:
                        self.logger.info(f'小红书监控完成 - {nickname} 无新内容')
                        results.append({'url': url, 'nickname': nickname, 'status': 'no_content', 'data': None})
                        
                except Exception as e:
                    self.logger.error(f'小红书监控失败 - {nickname}: {e}')
                    results.append({'url': url, 'nickname': nickname, 'status': 'failed', 'error': str(e)})
                    all_success = False
            
            if results:
                new_content_count = len([r for r in results if r['status'] == 'new_content'])
                if new_content_count > 0:
                    return {'status': 'success', 'data': results, 'message': f'发现 {new_content_count} 个新内容'}
                else:
                    return {'status': 'success', 'data': results, 'message': '无新内容'}
            else:
                return {'status': 'success', 'data': None, 'message': '无有效配置'}
            
        except Exception as e:
            self.logger.error(f'小红书监控失败: {e}')
            return {'status': 'failed', 'data': None, 'message': str(e)}
    
    def run_all_monitors(self):
        """运行所有监控任务"""
        results = {
            'weibo': None,
            'bilibili': None,
            'douyin': None,
            'xiaohongshu': None,
            'timestamp': datetime.now().isoformat()
        }
        
        self.logger.info('监控任务已执行')
        
        # 运行各平台监控
        results['weibo'] = self.run_weibo_monitor()
        results['bilibili'] = self.run_bilibili_monitor()
        results['douyin'] = self.run_douyin_monitor()
        results['xiaohongshu'] = self.run_xiaohongshu_monitor()
        
        # 记录监控结果摘要
        summary_lines = []
        for platform, result in results.items():
            if platform == 'timestamp':
                continue
            if result and result.get('status') == 'failed':
                summary_lines.append(f'{platform}监控失败: {result.get("message", "未知错误")}')
            elif result and result.get('status') == 'success':
                if result.get('data'):
                    summary_lines.append(f'{platform}监控成功: {result.get("message", "发现新内容")}')
                else:
                    summary_lines.append(f'{platform}监控成功: {result.get("message", "无新内容")}')
        
        if summary_lines:
            self.logger.info('监控结果摘要: ' + '; '.join(summary_lines))
        
        return results

# 创建全局监控服务实例
monitor_service = MonitorService()