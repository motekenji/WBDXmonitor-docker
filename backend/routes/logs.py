from flask import Blueprint, jsonify, request
import os
import logging
from datetime import datetime
import re

logger = logging.getLogger(__name__)

logs_bp = Blueprint('logs', __name__, url_prefix='/api/logs')

def parse_log_line(line):
    """解析日志行"""
    # 匹配日志格式: 2024-01-15 10:30:00 [INFO] [WEIBO] 消息内容
    pattern = r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \[(\w+)\] \[(\w+)\] (.+)'
    match = re.match(pattern, line.strip())
    
    if match:
        timestamp, level, platform, message = match.groups()
        return {
            'timestamp': timestamp,
            'level': level,
            'platform': platform.lower(),
            'message': message
        }
    else:
        # 如果不匹配标准格式，返回原始行
        return {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'level': 'INFO',
            'platform': 'system',
            'message': line.strip()
        }

def read_log_files():
    """读取所有日志文件"""
    logs = []
    log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'log')
    
    # 读取主监控日志
    monitor_log_file = os.path.join(log_dir, 'monitor.log')
    if os.path.exists(monitor_log_file):
        try:
            with open(monitor_log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        logs.append(parse_log_line(line))
        except Exception as e:
            logger.error(f"读取监控日志失败: {e}")
    
    # 读取各平台的日志文件（如果存在）
    platform_files = {
        'weibo': 'wbIds.txt',
        'bilibili': 'bilibili.txt',
        'douyin': 'douyin.txt',
        'xiaohongshu': 'xiaohongshu.txt'
    }
    
    for platform, filename in platform_files.items():
        file_path = os.path.join(log_dir, filename)
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        # 获取文件修改时间作为日志时间
                        mtime = os.path.getmtime(file_path)
                        timestamp = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
                        
                        logs.append({
                            'timestamp': timestamp,
                            'level': 'INFO',
                            'platform': platform,
                            'message': f'数据更新: {content[:100]}...' if len(content) > 100 else f'数据更新: {content}'
                        })
            except Exception as e:
                logger.error(f"读取{platform}日志失败: {e}")
    
    # 按时间排序
    logs.sort(key=lambda x: x['timestamp'], reverse=True)
    return logs

@logs_bp.route('', methods=['GET'])
def get_logs():
    """获取运行日志"""
    try:
        # 获取查询参数
        platform = request.args.get('platform', '').lower()
        start_time = request.args.get('start_time', '')
        end_time = request.args.get('end_time', '')
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 50))
        
        # 读取所有日志
        all_logs = read_log_files()
        
        # 平台筛选
        if platform and platform != 'all':
            all_logs = [log for log in all_logs if log['platform'] == platform]
        
        # 时间筛选
        if start_time:
            try:
                start_dt = datetime.strptime(start_time, '%Y-%m-%d %H:%M:%S')
                all_logs = [log for log in all_logs if datetime.strptime(log['timestamp'], '%Y-%m-%d %H:%M:%S') >= start_dt]
            except ValueError:
                pass
        
        if end_time:
            try:
                end_dt = datetime.strptime(end_time, '%Y-%m-%d %H:%M:%S')
                all_logs = [log for log in all_logs if datetime.strptime(log['timestamp'], '%Y-%m-%d %H:%M:%S') <= end_dt]
            except ValueError:
                pass
        
        # 分页
        total = len(all_logs)
        start_idx = (page - 1) * limit
        end_idx = start_idx + limit
        logs = all_logs[start_idx:end_idx]
        
        return jsonify({
            'logs': logs,
            'total': total,
            'page': page,
            'limit': limit,
            'total_pages': (total + limit - 1) // limit
        })
        
    except Exception as e:
        logger.error(f"获取日志失败: {e}")
        return jsonify({'error': str(e)}), 500

@logs_bp.route('/platforms', methods=['GET'])
def get_log_platforms():
    """获取可用的平台列表"""
    try:
        platforms = ['all', 'weibo', 'bilibili', 'douyin', 'xiaohongshu', 'system']
        return jsonify({'platforms': platforms})
    except Exception as e:
        logger.error(f"获取平台列表失败: {e}")
        return jsonify({'error': str(e)}), 500

@logs_bp.route('/clear', methods=['POST'])
def clear_logs():
    """清空日志"""
    try:
        log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'log')
        
        # 清空主监控日志
        monitor_log_file = os.path.join(log_dir, 'monitor.log')
        if os.path.exists(monitor_log_file):
            with open(monitor_log_file, 'w', encoding='utf-8') as f:
                f.write('')
        
        return jsonify({'success': True, 'message': '日志已清空'})
    except Exception as e:
        logger.error(f"清空日志失败: {e}")
        return jsonify({'success': False, 'message': f'清空失败: {str(e)}'}), 500