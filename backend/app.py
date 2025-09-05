import os
import json
import logging
import sys
from flask import Flask, jsonify, request, send_from_directory, send_file
from flask_cors import CORS
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
import pytz
import threading
import atexit
from monitor_service import monitor_service

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# 确保log目录存在
log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'log')
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

# 配置日志
class ImportantLogFilter(logging.Filter):
    """只保留重要的日志信息"""
    def filter(self, record):
        # 保留的重要日志关键词
        important_keywords = [
            '监控已启动', '监控已停止', '监控间隔已设置', '监控任务已执行',
            '微博监控完成', 'B站监控完成', '抖音监控完成', '小红书监控完成',
            '发现新内容', '钉钉通知发送', '配置已更新', '日志已清空',
            '启动Flask应用', '调度器已启动', '错误', 'ERROR', 'WARNING',
            '开始初始化全局监控变量', '从配置文件加载', '全局监控变量初始化完成',
            '配置文件中未找到', '使用默认值', '调试', '原始请求数据', 'Content-Type', '请求头'
        ]
        
        # 过滤掉werkzeug的HTTP请求日志
        if record.name == 'werkzeug':
            return False
            
        # 过滤掉apscheduler的调度日志
        if record.name.startswith('apscheduler') and record.levelno < logging.WARNING:
            return False
            
        # 允许platforms相关的调试日志通过
        if record.name.startswith('routes.platforms'):
            return True
            
        # 检查是否包含重要关键词
        message = record.getMessage()
        return any(keyword in message for keyword in important_keywords) or record.levelno >= logging.WARNING

# 创建文件处理器并添加过滤器
file_handler = logging.FileHandler(os.path.join(log_dir, 'monitor.log'), encoding='utf-8')
file_handler.addFilter(ImportantLogFilter())
file_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] [%(name)s] %(message)s'))

# 控制台处理器保持原样，方便调试
console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] [%(name)s] %(message)s'))

# 配置根日志记录器
logging.basicConfig(
    level=logging.INFO,
    handlers=[file_handler, console_handler]
)

# 设置werkzeug日志级别为WARNING，减少HTTP请求日志
logging.getLogger('werkzeug').setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

from wbmonitor import WBMonitor
from bzmonitor import bzMonitor
from dymonitor import dyMonitor
from xhsmonitor import xhsMonitor

app = Flask(__name__, static_folder='../frontend/dist', static_url_path='')
# 设置Flask应用的JSON编码配置
app.config['JSON_AS_ASCII'] = False
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = True
CORS(app)

# 注册蓝图
from routes import register_blueprints
register_blueprints(app)

# 全局变量
scheduler = BackgroundScheduler()
monitor_status = 'stopped'
monitor_interval = 30  # 默认30分钟
last_run_time = None
next_run_time = None
monitor_lock = threading.Lock()

# 配置文件路径
CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config.json')
DINGTALK_CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dingtalk_config.py')

def migrate_config_format(config):
    """迁移配置格式，将旧格式转换为新格式"""
    migrated = False
    
    # 检查并转换抖音配置
    if 'douyin_urls' in config and config['douyin_urls']:
        new_douyin_urls = []
        for item in config['douyin_urls']:
            if isinstance(item, str):
                # 旧格式：字符串URL
                new_douyin_urls.append({
                    'url': item,
                    'nickname': '抖音用户'  # 默认昵称
                })
                migrated = True
            elif isinstance(item, dict) and 'url' in item:
                # 新格式：已经是对象
                if 'nickname' not in item:
                    item['nickname'] = '抖音用户'  # 添加默认昵称
                    migrated = True
                new_douyin_urls.append(item)
        config['douyin_urls'] = new_douyin_urls
    
    # 检查并转换小红书配置
    if 'xiaohongshu_urls' in config and config['xiaohongshu_urls']:
        new_xiaohongshu_urls = []
        for item in config['xiaohongshu_urls']:
            if isinstance(item, str):
                # 旧格式：字符串URL
                new_xiaohongshu_urls.append({
                    'url': item,
                    'nickname': '小红书用户'  # 默认昵称
                })
                migrated = True
            elif isinstance(item, dict) and 'url' in item:
                # 新格式：已经是对象
                if 'nickname' not in item:
                    item['nickname'] = '小红书用户'  # 添加默认昵称
                    migrated = True
                new_xiaohongshu_urls.append(item)
        config['xiaohongshu_urls'] = new_xiaohongshu_urls
    
    if migrated:
        logger.info("检测到旧格式配置，已自动转换为新格式")
        save_config(config)  # 保存迁移后的配置
    
    return config

def load_config():
    """加载配置文件"""
    logger.info(f"开始加载配置文件: {CONFIG_FILE}")
    try:
        if os.path.exists(CONFIG_FILE):
            logger.info("配置文件存在，正在读取...")
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                logger.info(f"配置文件加载成功: {config}")
                # 执行配置格式迁移
                config = migrate_config_format(config)
                return config
        else:
            logger.warning(f"配置文件不存在: {CONFIG_FILE}")
    except Exception as e:
        logger.error(f"加载配置文件失败: {e}")
    
    # 默认配置
    default_config = {
        'weibo_uids': [],
        'bilibili_names': [],
        'douyin_urls': [],
        'xiaohongshu_urls': [],
        'monitor_status': 'stopped',
        'monitor_interval': 30,
        'last_run_time': None
    }
    logger.info(f"使用默认配置: {default_config}")
    save_config(default_config)
    return default_config

def save_config(config):
    """保存配置文件"""
    logger.info(f"开始保存配置文件: {CONFIG_FILE}")
    logger.info(f"要保存的配置: {config}")
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        logger.info("配置文件保存成功")
        return True
    except Exception as e:
        logger.error(f"保存配置文件失败: {e}")
        return False

def load_dingtalk_config():
    """加载钉钉配置"""
    try:
        if os.path.exists(DINGTALK_CONFIG_FILE):
            # 动态导入配置文件
            import importlib.util
            spec = importlib.util.spec_from_file_location("dingtalk_config", DINGTALK_CONFIG_FILE)
            config_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(config_module)
            
            return {
                'webhook': getattr(config_module, 'DINGTALK_WEBHOOK', ''),
                'secret': getattr(config_module, 'DINGTALK_SECRET', ''),
                'keyword': getattr(config_module, 'SECURITY_KEYWORD', '')
            }
    except Exception as e:
        logger.error(f"加载钉钉配置失败: {e}")
    
    return {
        'webhook': '',
        'secret': '',
        'keyword': ''
    }

def save_dingtalk_config(config):
    """保存钉钉配置"""
    try:
        content = f'''# 钉钉机器人配置
DINGTALK_WEBHOOK = "{config.get('webhook', '')}"
DINGTALK_SECRET = "{config.get('secret', '')}"
SECURITY_KEYWORD = "{config.get('keyword', '')}"
'''
        with open(DINGTALK_CONFIG_FILE, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    except Exception as e:
        logger.error(f"保存钉钉配置失败: {e}")
        return False

def run_monitor():
    """执行监控任务"""
    global last_run_time
    with monitor_lock:
        try:
            # 使用Asia/Shanghai时区
            tz = pytz.timezone('Asia/Shanghai')
            last_run_time = datetime.now(tz).strftime('%Y-%m-%d %H:%M:%S')
            logger.info(f"开始执行监控任务: {last_run_time}")
            
            # 保存last_run_time到配置文件
            config = load_config()
            config['last_run_time'] = last_run_time
            save_config(config)
            
            # 使用集成的监控服务
            results = monitor_service.run_all_monitors()
            logger.info(f"监控任务执行完成: {results}")
            
        except Exception as e:
            logger.error(f"监控任务执行失败: {e}")

# 静态文件服务
@app.route('/')
def serve_index():
    """提供前端首页"""
    try:
        return send_file('../frontend/dist/index.html')
    except Exception as e:
        logger.error(f"提供首页失败: {e}")
        return jsonify({'error': 'Frontend not found'}), 404

@app.route('/<path:path>')
def serve_static(path):
    """提供静态文件，如果文件不存在则返回index.html（用于SPA路由）"""
    # 如果是API路径，不处理
    if path.startswith('api/'):
        return jsonify({'error': 'API endpoint not found'}), 404
    
    try:
        # 尝试提供静态文件
        return send_from_directory('../frontend/dist', path)
    except:
        # 如果文件不存在，返回index.html（用于前端路由）
        try:
            return send_file('../frontend/dist/index.html')
        except Exception as e:
            logger.error(f"提供静态文件失败: {e}")
            return jsonify({'error': 'File not found'}), 404

# 健康检查端点
@app.route('/health', methods=['GET'])
def health_check():
    """健康检查端点"""
    try:
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'service': 'wbdxmonitor'
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat(),
            'service': 'wbdxmonitor'
        }), 500

# API路由定义
@app.route('/api/monitor/status', methods=['GET'])
def get_monitor_status():
    """获取监控状态"""
    global next_run_time, last_run_time
    
    # 从配置文件读取最新的last_run_time
    try:
        config = load_config()
        config_last_run_time = config.get('last_run_time')
        if config_last_run_time:
            last_run_time = config_last_run_time
    except Exception as e:
        logger.error(f"读取配置文件中的last_run_time失败: {e}")
    
    if scheduler.running and monitor_status == 'running':
        jobs = scheduler.get_jobs()
        if jobs and jobs[0].next_run_time:
            # 转换为Asia/Shanghai时区
            tz = pytz.timezone('Asia/Shanghai')
            next_run_utc = jobs[0].next_run_time
            if next_run_utc.tzinfo is None:
                next_run_utc = pytz.utc.localize(next_run_utc)
            next_run_local = next_run_utc.astimezone(tz)
            next_run_time = next_run_local.strftime('%Y-%m-%d %H:%M:%S')
        else:
            next_run_time = None
    
    return jsonify({
        'status': monitor_status,
        'interval': monitor_interval,
        'last_run_time': last_run_time,
        'next_run_time': next_run_time
    })

@app.route('/api/monitor/start', methods=['POST'])
def start_monitor():
    """启动监控"""
    global monitor_status, next_run_time
    try:
        if not scheduler.running:
            scheduler.start()
        
        # 清除现有任务
        scheduler.remove_all_jobs()
        
        # 添加定时任务
        scheduler.add_job(
            func=run_monitor,
            trigger=IntervalTrigger(minutes=monitor_interval),
            id='monitor_job',
            name='监控任务',
            replace_existing=True
        )
        
        monitor_status = 'running'
        
        # 保存状态到配置文件
        config = load_config()
        config['monitor_status'] = monitor_status
        config['monitor_interval'] = monitor_interval
        save_config(config)
        logger.info("监控状态已保存到配置文件")
        
        jobs = scheduler.get_jobs()
        if jobs and jobs[0].next_run_time:
            # 转换为Asia/Shanghai时区
            tz = pytz.timezone('Asia/Shanghai')
            next_run_utc = jobs[0].next_run_time
            if next_run_utc.tzinfo is None:
                next_run_utc = pytz.utc.localize(next_run_utc)
            next_run_local = next_run_utc.astimezone(tz)
            next_run_time = next_run_local.strftime('%Y-%m-%d %H:%M:%S')
        else:
            next_run_time = None
        
        logger.info(f"监控已启动，间隔: {monitor_interval}分钟")
        return jsonify({'success': True, 'message': '监控已启动'})
    except Exception as e:
        logger.error(f"启动监控失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/monitor/stop', methods=['POST'])
def stop_monitor():
    """停止监控"""
    global monitor_status, next_run_time
    try:
        scheduler.remove_all_jobs()
        monitor_status = 'stopped'
        next_run_time = None
        
        # 保存状态到配置文件
        config = load_config()
        config['monitor_status'] = monitor_status
        config['monitor_interval'] = monitor_interval
        save_config(config)
        logger.info("监控状态已保存到配置文件")
        
        logger.info("监控已停止")
        return jsonify({'success': True, 'message': '监控已停止'})
    except Exception as e:
        logger.error(f"停止监控失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/monitor/interval', methods=['POST'])
def set_monitor_interval():
    """设置监控间隔"""
    global monitor_interval
    try:
        data = request.get_json()
        new_interval = data.get('interval')
        
        if not isinstance(new_interval, int) or new_interval < 1:
            return jsonify({'success': False, 'message': '间隔时间必须是大于0的整数'}), 400
        
        monitor_interval = new_interval
        
        # 保存状态到配置文件
        config = load_config()
        config['monitor_status'] = monitor_status
        config['monitor_interval'] = monitor_interval
        save_config(config)
        logger.info("监控间隔已保存到配置文件")
        
        # 如果监控正在运行，重新启动以应用新间隔
        if monitor_status == 'running':
            start_monitor()
        
        logger.info(f"监控间隔修改完成: {monitor_interval}分钟")
        return jsonify({'success': True, 'message': f'监控间隔已设置为{monitor_interval}分钟'})
    except Exception as e:
        logger.error(f"设置监控间隔失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/monitor/execute', methods=['POST'])
def execute_monitor():
    """手动执行监控"""
    try:
        run_monitor()
        return jsonify({'success': True, 'message': '监控任务已执行'})
    except Exception as e:
        logger.error(f"执行监控失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/monitor/run', methods=['POST'])
def run_monitor_now():
    """立即执行监控（前端兼容接口）"""
    try:
        run_monitor()
        return jsonify({'success': True, 'message': '监控任务已执行'})
    except Exception as e:
        logger.error(f"执行监控失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

# 平台管理API
@app.route('/api/platforms', methods=['GET'])
def get_platforms():
    """获取平台配置"""
    try:
        config = load_config()
        return jsonify({
            'weibo_uids': config.get('weibo_uids', []),
            'bilibili_names': config.get('bilibili_names', []),
            'douyin_urls': config.get('douyin_urls', []),
            'xiaohongshu_urls': config.get('xiaohongshu_urls', [])
        })
    except Exception as e:
        logger.error(f"获取平台配置失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/platforms/weibo', methods=['GET'])
def get_weibo_config():
    """获取微博配置"""
    try:
        config = load_config()
        return jsonify({'uids': config.get('weibo_uids', [])})
    except Exception as e:
        logger.error(f"获取微博配置失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/platforms/weibo', methods=['POST'])
def add_weibo_uid():
    """添加微博UID"""
    try:
        data = request.get_json()
        uid = data.get('uid')
        
        if not uid:
            return jsonify({'success': False, 'message': 'UID不能为空'}), 400
        
        config = load_config()
        if uid not in config['weibo_uids']:
            config['weibo_uids'].append(uid)
            save_config(config)
        
        return jsonify({'success': True, 'message': '微博UID添加成功'})
    except Exception as e:
        logger.error(f"添加微博UID失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/platforms/weibo/<uid>', methods=['DELETE'])
def delete_weibo_uid(uid):
    """删除微博UID"""
    try:
        config = load_config()
        if uid in config['weibo_uids']:
            config['weibo_uids'].remove(uid)
            save_config(config)
        
        return jsonify({'success': True, 'message': '微博UID删除成功'})
    except Exception as e:
        logger.error(f"删除微博UID失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/platforms/bilibili', methods=['GET'])
def get_bilibili_config():
    """获取B站配置"""
    try:
        config = load_config()
        return jsonify({'names': config.get('bilibili_names', [])})
    except Exception as e:
        logger.error(f"获取B站配置失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/platforms/bilibili', methods=['POST'])
def add_bilibili_name():
    """添加B站昵称"""
    try:
        data = request.get_json()
        name = data.get('name')
        
        if not name:
            return jsonify({'success': False, 'message': '昵称不能为空'}), 400
        
        config = load_config()
        if name not in config['bilibili_names']:
            config['bilibili_names'].append(name)
            save_config(config)
        
        return jsonify({'success': True, 'message': 'B站昵称添加成功'})
    except Exception as e:
        logger.error(f"添加B站昵称失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/platforms/bilibili/<name>', methods=['DELETE'])
def delete_bilibili_name(name):
    """删除B站昵称"""
    try:
        config = load_config()
        if name in config['bilibili_names']:
            config['bilibili_names'].remove(name)
            save_config(config)
        
        return jsonify({'success': True, 'message': 'B站昵称删除成功'})
    except Exception as e:
        logger.error(f"删除B站昵称失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/platforms/douyin', methods=['GET'])
def get_douyin_config():
    """获取抖音配置"""
    try:
        config = load_config()
        return jsonify({'urls': config.get('douyin_urls', [])})
    except Exception as e:
        logger.error(f"获取抖音配置失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/platforms/douyin', methods=['POST'])
def add_douyin_url():
    """添加抖音URL"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        nickname = data.get('nickname', '').strip()
        
        if not url:
            return jsonify({'success': False, 'message': '抖音URL不能为空'}), 400
        
        if not nickname:
            return jsonify({'success': False, 'message': '昵称不能为空'}), 400
        
        config = load_config()
        douyin_urls = config.get('douyin_urls', [])
        
        # 检查URL是否已存在
        for item in douyin_urls:
            if isinstance(item, dict) and item.get('url') == url:
                return jsonify({'success': False, 'message': '抖音URL已存在'}), 400
            elif isinstance(item, str) and item == url:
                return jsonify({'success': False, 'message': '抖音URL已存在'}), 400
        
        douyin_urls.append({'url': url, 'nickname': nickname})
        config['douyin_urls'] = douyin_urls
        save_config(config)
        
        return jsonify({'success': True, 'message': '抖音URL添加成功'})
    except Exception as e:
        logger.error(f"添加抖音URL失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/platforms/douyin/<path:url>', methods=['DELETE'])
def delete_douyin_url(url):
    """删除抖音URL"""
    try:
        config = load_config()
        douyin_urls = config.get('douyin_urls', [])
        
        # 查找并删除URL
        found = False
        for i, item in enumerate(douyin_urls):
            if isinstance(item, dict) and item.get('url') == url:
                douyin_urls.pop(i)
                found = True
                break
            elif isinstance(item, str) and item == url:
                douyin_urls.pop(i)
                found = True
                break
        
        if found:
            config['douyin_urls'] = douyin_urls
            save_config(config)
            return jsonify({'success': True, 'message': '抖音URL删除成功'})
        else:
            return jsonify({'success': False, 'message': '抖音URL不存在'}), 404
    except Exception as e:
        logger.error(f"删除抖音URL失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/platforms/xiaohongshu', methods=['GET'])
def get_xiaohongshu_config():
    """获取小红书配置"""
    try:
        config = load_config()
        return jsonify({'urls': config.get('xiaohongshu_urls', [])})
    except Exception as e:
        logger.error(f"获取小红书配置失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/platforms/xiaohongshu', methods=['POST'])
def add_xiaohongshu_url():
    """添加小红书URL"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        nickname = data.get('nickname', '').strip()
        
        if not url:
            return jsonify({'success': False, 'message': '小红书URL不能为空'}), 400
        
        if not nickname:
            return jsonify({'success': False, 'message': '昵称不能为空'}), 400
        
        config = load_config()
        xiaohongshu_urls = config.get('xiaohongshu_urls', [])
        
        # 检查URL是否已存在
        for item in xiaohongshu_urls:
            if isinstance(item, dict) and item.get('url') == url:
                return jsonify({'success': False, 'message': '小红书URL已存在'}), 400
            elif isinstance(item, str) and item == url:
                return jsonify({'success': False, 'message': '小红书URL已存在'}), 400
        
        xiaohongshu_urls.append({'url': url, 'nickname': nickname})
        config['xiaohongshu_urls'] = xiaohongshu_urls
        save_config(config)
        
        return jsonify({'success': True, 'message': '小红书URL添加成功'})
    except Exception as e:
        logger.error(f"添加小红书URL失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/platforms/xiaohongshu/<path:url>', methods=['DELETE'])
def delete_xiaohongshu_url(url):
    """删除小红书URL"""
    try:
        config = load_config()
        xiaohongshu_urls = config.get('xiaohongshu_urls', [])
        
        # 查找并删除URL
        found = False
        for i, item in enumerate(xiaohongshu_urls):
            if isinstance(item, dict) and item.get('url') == url:
                xiaohongshu_urls.pop(i)
                found = True
                break
            elif isinstance(item, str) and item == url:
                xiaohongshu_urls.pop(i)
                found = True
                break
        
        if found:
            config['xiaohongshu_urls'] = xiaohongshu_urls
            save_config(config)
            return jsonify({'success': True, 'message': '小红书URL删除成功'})
        else:
            return jsonify({'success': False, 'message': '小红书URL不存在'}), 404
    except Exception as e:
        logger.error(f"删除小红书URL失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

# 钉钉配置API
@app.route('/api/dingtalk', methods=['GET'])
def get_dingtalk_config():
    """获取钉钉配置"""
    try:
        config = load_dingtalk_config()
        return jsonify(config)
    except Exception as e:
        logger.error(f"获取钉钉配置失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/dingtalk', methods=['PUT'])
def update_dingtalk_config():
    """更新钉钉配置"""
    try:
        data = request.get_json()
        
        if save_dingtalk_config(data):
            return jsonify({'success': True, 'message': '钉钉配置保存成功'})
        else:
            return jsonify({'success': False, 'message': '钉钉配置保存失败'}), 500
    except Exception as e:
        logger.error(f"更新钉钉配置失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/dingtalk/test', methods=['POST'])
def test_dingtalk_connection():
    """测试钉钉连接"""
    try:
        # 使用监控服务中的钉钉通知功能进行测试
        result = monitor_service.notify_user("钉钉连接测试", "这是一条测试消息，如果您收到此消息，说明钉钉配置正确。")
        
        if result:
            return jsonify({'success': True, 'message': '钉钉连接测试成功'})
        else:
            return jsonify({'success': False, 'message': '钉钉连接测试失败'}), 500
    except Exception as e:
        logger.error(f"钉钉连接测试失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

# 日志查看API
@app.route('/api/logs', methods=['GET'])
def get_logs():
    """获取日志"""
    try:
        # 获取查询参数
        platform = request.args.get('platform', '')
        date = request.args.get('date', '')
        keyword = request.args.get('keyword', '')
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('pageSize', 50))
        
        # 读取日志文件
        log_file = os.path.join(log_dir, 'monitor.log')
        logs = []
        
        if os.path.exists(log_file):
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # 解析日志并过滤
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # 简单的日志解析
                try:
                    # 格式: 2025-08-29 18:00:14,485 [INFO] [__main__] 启动Flask应用
                    parts = line.split(' ', 3)
                    if len(parts) >= 4:
                        timestamp = f"{parts[0]} {parts[1].split(',')[0]}"
                        level = parts[2].strip('[]')
                        module = parts[3].split(']')[0].strip('[')
                        message = '] '.join(parts[3].split('] ')[1:]) if '] ' in parts[3] else parts[3]
                        
                        # 应用过滤条件
                        if platform and platform.lower() not in message.lower():
                            continue
                        if date and not timestamp.startswith(date):
                            continue
                        if keyword and keyword.lower() not in message.lower():
                            continue
                        
                        logs.append({
                            'timestamp': timestamp,
                            'level': level,
                            'module': module,
                            'message': message,
                            'platform': '系统'  # 默认平台
                        })
                except:
                    # 如果解析失败，直接添加原始行
                    logs.append({
                        'timestamp': '',
                        'level': 'INFO',
                        'module': 'system',
                        'message': line,
                        'platform': '系统'
                    })
        
        # 按时间倒序排列
        logs.reverse()
        
        # 分页
        total = len(logs)
        start = (page - 1) * page_size
        end = start + page_size
        page_logs = logs[start:end]
        
        return jsonify({
            'logs': page_logs,
            'total': total,
            'page': page,
            'pageSize': page_size
        })
    except Exception as e:
        logger.error(f"获取日志失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/logs/clear', methods=['POST'])
def clear_logs():
    """清空日志"""
    try:
        log_file = os.path.join(log_dir, 'monitor.log')
        if os.path.exists(log_file):
            open(log_file, 'w').close()
        
        logger.info("日志已清空")
        return jsonify({'success': True, 'message': '日志已清空'})
    except Exception as e:
        logger.error(f"清空日志失败: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

# 初始化配置
config = load_config()
logger.info("开始初始化全局监控变量")

# 从配置文件中加载监控状态和间隔
if 'monitor_status' in config:
    monitor_status = config['monitor_status']
    logger.info(f"从配置文件加载监控状态: {monitor_status}")
else:
    logger.warning("配置文件中未找到monitor_status，使用默认值: stopped")
    monitor_status = 'stopped'

if 'monitor_interval' in config:
    monitor_interval = config['monitor_interval']
    logger.info(f"从配置文件加载监控间隔: {monitor_interval}分钟")
else:
    logger.warning("配置文件中未找到monitor_interval，使用默认值: 30分钟")
    monitor_interval = 30

# 从配置文件中加载上次运行时间
if 'last_run_time' in config:
    last_run_time = config['last_run_time']
    logger.info(f"从配置文件加载上次运行时间: {last_run_time}")
else:
    logger.warning("配置文件中未找到last_run_time，使用默认值: None")
    last_run_time = None

logger.info(f"全局监控变量初始化完成 - 状态: {monitor_status}, 间隔: {monitor_interval}分钟, 上次运行: {last_run_time}")

# 初始化调度器
def init_scheduler():
    """初始化调度器"""
    try:
        if not scheduler.running:
            scheduler.start()
            logger.info("调度器已启动")
        
        # 注册应用关闭时停止调度器
        atexit.register(lambda: scheduler.shutdown())
        
    except Exception as e:
        logger.error(f"初始化调度器失败: {e}")

if __name__ == '__main__':
    try:
        logger.info("启动Flask应用")
        
        # 初始化调度器
        init_scheduler()
        
        app.run(debug=True, host='0.0.0.0', port=5000)
    except Exception as e:
        logger.error(f"启动Flask应用失败: {e}")
    finally:
        # 确保调度器正确关闭
        if scheduler.running:
            scheduler.shutdown()