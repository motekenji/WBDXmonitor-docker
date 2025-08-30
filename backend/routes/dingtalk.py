from flask import Blueprint, jsonify, request
import requests
import logging

logger = logging.getLogger(__name__)

dingtalk_bp = Blueprint('dingtalk', __name__, url_prefix='/api/dingtalk')

@dingtalk_bp.route('/config', methods=['GET'])
def get_dingtalk_config():
    """获取钉钉配置"""
    try:
        from app import load_dingtalk_config
        config = load_dingtalk_config()
        return jsonify(config)
    except Exception as e:
        logger.error(f"获取钉钉配置失败: {e}")
        return jsonify({'error': str(e)}), 500

@dingtalk_bp.route('/config', methods=['POST'])
def update_dingtalk_config():
    """更新钉钉配置"""
    try:
        data = request.get_json()
        webhook = data.get('webhook', '').strip()
        secret = data.get('secret', '').strip()
        keyword = data.get('keyword', '').strip()
        
        if not webhook:
            return jsonify({'success': False, 'message': 'Webhook地址不能为空'}), 400
        
        from app import save_dingtalk_config
        config = {
            'webhook': webhook,
            'secret': secret,
            'keyword': keyword
        }
        
        if save_dingtalk_config(config):
            return jsonify({'success': True, 'message': '钉钉配置更新成功'})
        else:
            return jsonify({'success': False, 'message': '配置保存失败'}), 500
    except Exception as e:
        logger.error(f"更新钉钉配置失败: {e}")
        return jsonify({'success': False, 'message': f'更新失败: {str(e)}'}), 500

@dingtalk_bp.route('/test', methods=['POST'])
def test_dingtalk_connection():
    """测试钉钉机器人连接"""
    try:
        from app import load_dingtalk_config
        config = load_dingtalk_config()
        webhook = config.get('webhook', '')
        
        if not webhook:
            return jsonify({'success': False, 'message': 'Webhook地址未配置'}), 400
        
        # 发送测试消息
        test_message = {
            "msgtype": "text",
            "text": {
                "content": "WBDXmonitor Web管理界面测试消息"
            }
        }
        
        # 如果配置了安全关键词，添加到消息中
        keyword = config.get('keyword', '')
        if keyword:
            test_message['text']['content'] = f"{keyword} {test_message['text']['content']}"
        
        response = requests.post(webhook, json=test_message, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('errcode') == 0:
                return jsonify({'success': True, 'message': '测试消息发送成功'})
            else:
                return jsonify({
                    'success': False, 
                    'message': f'发送失败: {result.get("errmsg", "未知错误")}'
                }), 400
        else:
            return jsonify({
                'success': False, 
                'message': f'HTTP错误: {response.status_code}'
            }), 400
            
    except requests.exceptions.Timeout:
        return jsonify({'success': False, 'message': '请求超时，请检查网络连接'}), 400
    except requests.exceptions.RequestException as e:
        return jsonify({'success': False, 'message': f'网络请求失败: {str(e)}'}), 400
    except Exception as e:
        logger.error(f"测试钉钉连接失败: {e}")
        return jsonify({'success': False, 'message': f'测试失败: {str(e)}'}), 500