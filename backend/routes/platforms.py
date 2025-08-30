from flask import Blueprint, jsonify, request
import logging

logger = logging.getLogger(__name__)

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
        logger.error(f"获取微博监控列表失败: {e}")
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
        logger.error(f"添加微博UID失败: {e}")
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
        logger.error(f"删除微博UID失败: {e}")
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
        logger.error(f"获取B站监控列表失败: {e}")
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
        logger.error(f"添加B站昵称失败: {e}")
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
        logger.error(f"删除B站昵称失败: {e}")
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500

@platforms_bp.route('/douyin', methods=['GET'])
def get_douyin_targets():
    """获取抖音监控URL列表"""
    try:
        from app import load_config
        config = load_config()
        urls = config.get('douyin_urls', [])
        return jsonify({'urls': urls})
    except Exception as e:
        logger.error(f"获取抖音监控URL失败: {e}")
        return jsonify({'error': str(e)}), 500

@platforms_bp.route('/douyin', methods=['POST'])
def add_douyin_target():
    """添加抖音监控URL"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'success': False, 'message': 'URL不能为空'}), 400
        
        from app import load_config, save_config
        config = load_config()
        
        if 'douyin_urls' not in config:
            config['douyin_urls'] = []
        
        urls = config['douyin_urls']
        if url in urls:
            return jsonify({'success': False, 'message': 'URL已存在'}), 400
        
        urls.append(url)
        save_config(config)
        
        return jsonify({'success': True, 'message': '抖音URL添加成功'})
    except Exception as e:
        logger.error(f"添加抖音URL失败: {e}")
        return jsonify({'success': False, 'message': f'添加失败: {str(e)}'}), 500

@platforms_bp.route('/douyin/<path:url>', methods=['DELETE'])
def delete_douyin_target(url):
    """删除抖音监控URL"""
    try:
        from app import load_config, save_config
        config = load_config()
        
        urls = config.get('douyin_urls', [])
        if url not in urls:
            return jsonify({'success': False, 'message': 'URL不存在'}), 404
        
        urls.remove(url)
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
        return jsonify({'urls': urls})
    except Exception as e:
        logger.error(f"获取小红书监控URL失败: {e}")
        return jsonify({'error': str(e)}), 500

@platforms_bp.route('/xiaohongshu', methods=['POST'])
def add_xiaohongshu_target():
    """添加小红书监控URL"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'success': False, 'message': 'URL不能为空'}), 400
        
        from app import load_config, save_config
        config = load_config()
        
        if 'xiaohongshu_urls' not in config:
            config['xiaohongshu_urls'] = []
        
        urls = config['xiaohongshu_urls']
        if url in urls:
            return jsonify({'success': False, 'message': 'URL已存在'}), 400
        
        urls.append(url)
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
        if url not in urls:
            return jsonify({'success': False, 'message': 'URL不存在'}), 404
        
        urls.remove(url)
        save_config(config)
        
        return jsonify({'success': True, 'message': '小红书URL删除成功'})
    except Exception as e:
        logger.error(f"删除小红书URL失败: {e}")
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500