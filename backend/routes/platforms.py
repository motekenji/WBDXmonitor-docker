from flask import Blueprint, jsonify, request
import logging
from flask import current_app

# 使用app的logger
def get_logger():
    return current_app.logger if current_app else logging.getLogger('app')

platforms_bp = Blueprint('platforms', __name__, url_prefix='/api/platforms')

@platforms_bp.route('/weibo', methods=['GET'])
def get_weibo_targets():
    """获取微博监控列表"""
    try:
        from app import load_config
        config = load_config()
        uids = config.get('weibo_uids', [])
        return jsonify({'uids': uids})
    except Exception as e:
        get_logger().error(f"获取微博监控列表失败: {e}")
        return jsonify({'error': str(e)}), 500

@platforms_bp.route('/weibo', methods=['POST'])
def add_weibo_target():
    """添加微博UID"""
    try:
        data = request.get_json()
        uid = data.get('uid', '').strip()
        
        if not uid:
            return jsonify({'success': False, 'message': 'UID不能为空'}), 400
        
        from app import load_config, save_config
        config = load_config()
        
        if 'weibo_uids' not in config:
            config['weibo_uids'] = []
        
        uids = config['weibo_uids']
        if uid in uids:
            return jsonify({'success': False, 'message': 'UID已存在'}), 400
        
        uids.append(uid)
        save_config(config)
        
        return jsonify({'success': True, 'message': 'UID添加成功'})
    except Exception as e:
        get_logger().error(f"添加微博UID失败: {e}")
        return jsonify({'success': False, 'message': f'添加失败: {str(e)}'}), 500

@platforms_bp.route('/weibo/<uid>', methods=['DELETE'])
def delete_weibo_target(uid):
    """删除微博UID"""
    try:
        from app import load_config, save_config
        config = load_config()
        
        uids = config.get('weibo_uids', [])
        if uid not in uids:
            return jsonify({'success': False, 'message': 'UID不存在'}), 404
        
        uids.remove(uid)
        save_config(config)
        
        return jsonify({'success': True, 'message': 'UID删除成功'})
    except Exception as e:
        get_logger().error(f"删除微博UID失败: {e}")
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500

@platforms_bp.route('/bilibili', methods=['GET'])
def get_bilibili_targets():
    """获取B站监控列表"""
    try:
        from app import load_config
        config = load_config()
        names = config.get('bilibili_names', [])
        return jsonify({'names': names})
    except Exception as e:
        get_logger().error(f"获取B站监控列表失败: {e}")
        return jsonify({'error': str(e)}), 500

@platforms_bp.route('/bilibili', methods=['POST'])
def add_bilibili_target():
    """添加B站用户昵称"""
    try:
        data = request.get_json()
        name = data.get('name', '').strip()
        
        if not name:
            return jsonify({'success': False, 'message': '昵称不能为空'}), 400
        
        from app import load_config, save_config
        config = load_config()
        
        if 'bilibili_names' not in config:
            config['bilibili_names'] = []
        
        names = config['bilibili_names']
        if name in names:
            return jsonify({'success': False, 'message': '昵称已存在'}), 400
        
        names.append(name)
        save_config(config)
        
        return jsonify({'success': True, 'message': '昵称添加成功'})
    except Exception as e:
        get_logger().error(f"添加B站昵称失败: {e}")
        return jsonify({'success': False, 'message': f'添加失败: {str(e)}'}), 500

@platforms_bp.route('/bilibili/<name>', methods=['DELETE'])
def delete_bilibili_target(name):
    """删除B站用户昵称"""
    try:
        from app import load_config, save_config
        config = load_config()
        
        names = config.get('bilibili_names', [])
        if name not in names:
            return jsonify({'success': False, 'message': '昵称不存在'}), 404
        
        names.remove(name)
        save_config(config)
        
        return jsonify({'success': True, 'message': '昵称删除成功'})
    except Exception as e:
        get_logger().error(f"删除B站昵称失败: {e}")
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500

@platforms_bp.route('/douyin', methods=['GET'])
def get_douyin_targets():
    """获取抖音监控URL列表"""
    try:
        from app import load_config
        config = load_config()
        urls = config.get('douyin_urls', [])
        
        # 向后兼容：如果是字符串数组，转换为对象数组
        if urls and isinstance(urls[0], str):
            urls = [{'url': url, 'nickname': ''} for url in urls]
            
        return jsonify({'urls': urls})
    except Exception as e:
        get_logger().error(f"获取抖音监控URL失败: {e}")
        return jsonify({'error': str(e)}), 500

@platforms_bp.route('/douyin', methods=['POST'])
def add_douyin_target():
    """添加抖音监控目标"""
    try:
        # 调试：打印原始请求数据
        raw_data = request.data
        get_logger().info(f"原始请求数据: {raw_data}")
        get_logger().info(f"原始请求数据类型: {type(raw_data)}")
        get_logger().info(f"原始请求数据解码: {raw_data.decode('utf-8') if isinstance(raw_data, bytes) else raw_data}")
        get_logger().info(f"Content-Type: {request.content_type}")
        get_logger().info(f"请求头: {dict(request.headers)}")
        
        # 确保请求数据使用UTF-8编码
        data = request.get_json(force=True)
        get_logger().info(f"解析后的JSON数据: {data}")
        get_logger().info(f"解析后的JSON数据类型: {type(data)}")
        
        url = data.get('url', '').strip()
        nickname = data.get('nickname', '').strip()
        get_logger().info(f"提取的昵称: {repr(nickname)}")
        get_logger().info(f"提取的昵称类型: {type(nickname)}")
        get_logger().info(f"提取的昵称编码测试: {nickname.encode('utf-8') if nickname else 'empty'}")
        
        if not url:
            return jsonify({'success': False, 'message': 'URL不能为空'}), 400
        
        from app import load_config, save_config
        config = load_config()
        
        if 'douyin_urls' not in config:
            config['douyin_urls'] = []
        
        urls = config['douyin_urls']
        
        # 向后兼容：如果现有配置是字符串数组，转换为对象数组
        if urls and isinstance(urls[0], str):
            urls = [{'url': u, 'nickname': ''} for u in urls]
            config['douyin_urls'] = urls
        
        # 检查URL是否已存在
        for item in urls:
            if isinstance(item, dict) and item.get('url') == url:
                return jsonify({'success': False, 'message': 'URL已存在'}), 400
            elif isinstance(item, str) and item == url:
                return jsonify({'success': False, 'message': 'URL已存在'}), 400
        
        # 添加新的URL对象
        new_item = {'url': url, 'nickname': nickname}
        urls.append(new_item)
        save_config(config)
        
        return jsonify({'success': True, 'message': '抖音URL添加成功'})
    except Exception as e:
        get_logger().error(f"添加抖音URL失败: {e}")
        return jsonify({'success': False, 'message': f'添加失败: {str(e)}'}), 500

@platforms_bp.route('/douyin/<path:url>', methods=['DELETE'])
def delete_douyin_target(url):
    """删除抖音监控URL"""
    try:
        from app import load_config, save_config
        config = load_config()
        
        urls = config.get('douyin_urls', [])
        
        # 向后兼容：处理字符串数组格式
        found = False
        for i, item in enumerate(urls):
            if isinstance(item, dict) and item.get('url') == url:
                urls.pop(i)
                found = True
                break
            elif isinstance(item, str) and item == url:
                urls.pop(i)
                found = True
                break
        
        if not found:
            return jsonify({'success': False, 'message': 'URL不存在'}), 404
        
        save_config(config)
        
        return jsonify({'success': True, 'message': '抖音URL删除成功'})
    except Exception as e:
        logger.error(f"删除抖音URL失败: {e}")
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500

@platforms_bp.route('/xiaohongshu', methods=['GET'])
def get_xiaohongshu_targets():
    """获取小红书监控URL列表"""
    try:
        from app import load_config
        config = load_config()
        urls = config.get('xiaohongshu_urls', [])
        
        # 向后兼容：如果是字符串数组，转换为对象数组
        if urls and isinstance(urls[0], str):
            urls = [{'url': url, 'nickname': ''} for url in urls]
            
        return jsonify({'urls': urls})
    except Exception as e:
        logger.error(f"获取小红书监控URL失败: {e}")
        return jsonify({'error': str(e)}), 500

@platforms_bp.route('/xiaohongshu', methods=['POST'])
def add_xiaohongshu_target():
    """添加小红书监控目标"""
    try:
        # 确保请求数据使用UTF-8编码
        data = request.get_json(force=True)
        url = data.get('url', '').strip()
        nickname = data.get('nickname', '').strip()
        
        if not url:
            return jsonify({'success': False, 'message': 'URL不能为空'}), 400
        
        from app import load_config, save_config
        config = load_config()
        
        if 'xiaohongshu_urls' not in config:
            config['xiaohongshu_urls'] = []
        
        urls = config['xiaohongshu_urls']
        
        # 向后兼容：如果现有配置是字符串数组，转换为对象数组
        if urls and isinstance(urls[0], str):
            urls = [{'url': u, 'nickname': ''} for u in urls]
            config['xiaohongshu_urls'] = urls
        
        # 检查URL是否已存在
        for item in urls:
            if isinstance(item, dict) and item.get('url') == url:
                return jsonify({'success': False, 'message': 'URL已存在'}), 400
            elif isinstance(item, str) and item == url:
                return jsonify({'success': False, 'message': 'URL已存在'}), 400
        
        # 添加新的URL对象
        new_item = {'url': url, 'nickname': nickname}
        urls.append(new_item)
        save_config(config)
        
        return jsonify({'success': True, 'message': '小红书URL添加成功'})
    except Exception as e:
        logger.error(f"添加小红书URL失败: {e}")
        return jsonify({'success': False, 'message': f'添加失败: {str(e)}'}), 500

@platforms_bp.route('/xiaohongshu/<path:url>', methods=['DELETE'])
def delete_xiaohongshu_target(url):
    """删除小红书监控URL"""
    try:
        from app import load_config, save_config
        config = load_config()
        
        urls = config.get('xiaohongshu_urls', [])
        
        # 向后兼容：处理字符串数组格式
        found = False
        for i, item in enumerate(urls):
            if isinstance(item, dict) and item.get('url') == url:
                urls.pop(i)
                found = True
                break
            elif isinstance(item, str) and item == url:
                urls.pop(i)
                found = True
                break
        
        if not found:
            return jsonify({'success': False, 'message': 'URL不存在'}), 404
        
        save_config(config)
        
        return jsonify({'success': True, 'message': '小红书URL删除成功'})
    except Exception as e:
        logger.error(f"删除小红书URL失败: {e}")
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500