from flask import Blueprint, jsonify, request
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

monitor_bp = Blueprint('monitor', __name__, url_prefix='/api/monitor')

@monitor_bp.route('/status', methods=['GET'])
def get_monitor_status():
    """获取监控状态"""
    try:
        from app import monitor_status, monitor_interval, last_run_time, scheduler
        
        # 计算下次运行时间
        next_run = None
        if monitor_status == 'running' and last_run_time:
            try:
                last_time = datetime.strptime(last_run_time, '%Y-%m-%d %H:%M:%S')
                next_run = (last_time + timedelta(minutes=monitor_interval)).strftime('%Y-%m-%d %H:%M:%S')
            except:
                next_run = None
        
        return jsonify({
            'status': monitor_status,
            'interval': monitor_interval,
            'last_run_time': last_run_time,
            'next_run_time': next_run
        })
    except Exception as e:
        logger.error(f"获取监控状态失败: {e}")
        return jsonify({'error': str(e)}), 500

@monitor_bp.route('/start', methods=['POST'])
def start_monitor():
    """启动监控"""
    try:
        from app import scheduler, monitor_status, monitor_interval, run_monitor, save_config, load_config
        import app
        
        if monitor_status == 'running':
            return jsonify({'success': False, 'message': '监控已在运行中'})
        
        # 启动调度器
        if not scheduler.running:
            scheduler.start()
        
        # 添加定时任务
        scheduler.add_job(
            func=run_monitor,
            trigger='interval',
            minutes=monitor_interval,
            id='monitor_job',
            replace_existing=True
        )
        
        # 更新状态
        app.monitor_status = 'running'
        
        # 保存配置
        config = load_config()
        config['monitor_status'] = 'running'
        save_config(config)
        
        # 立即运行一次
        run_monitor()
        
        return jsonify({'success': True, 'message': '监控已启动'})
    except Exception as e:
        logger.error(f"启动监控失败: {e}")
        return jsonify({'success': False, 'message': f'启动失败: {str(e)}'}), 500

@monitor_bp.route('/stop', methods=['POST'])
def stop_monitor():
    """停止监控"""
    try:
        from app import scheduler, monitor_status, save_config, load_config
        import app
        
        if monitor_status == 'stopped':
            return jsonify({'success': False, 'message': '监控已停止'})
        
        # 移除定时任务
        try:
            scheduler.remove_job('monitor_job')
        except:
            pass
        
        # 更新状态
        app.monitor_status = 'stopped'
        
        # 保存配置
        config = load_config()
        config['monitor_status'] = 'stopped'
        save_config(config)
        
        return jsonify({'success': True, 'message': '监控已停止'})
    except Exception as e:
        logger.error(f"停止监控失败: {e}")
        return jsonify({'success': False, 'message': f'停止失败: {str(e)}'}), 500

@monitor_bp.route('/interval', methods=['POST'])
def set_monitor_interval():
    """设置监控间隔"""
    try:
        data = request.get_json()
        interval = data.get('interval')
        
        if not interval or not isinstance(interval, int) or interval < 1:
            return jsonify({'success': False, 'message': '间隔时间必须是大于0的整数'}), 400
        
        from app import monitor_status, scheduler, run_monitor, save_config, load_config
        import app
        
        # 更新间隔
        app.monitor_interval = interval
        
        # 如果监控正在运行，重新设置任务
        if monitor_status == 'running':
            try:
                scheduler.remove_job('monitor_job')
            except:
                pass
            
            scheduler.add_job(
                func=run_monitor,
                trigger='interval',
                minutes=interval,
                id='monitor_job',
                replace_existing=True
            )
        
        # 保存配置
        config = load_config()
        config['monitor_interval'] = interval
        save_config(config)
        
        return jsonify({'success': True, 'message': f'监控间隔已设置为{interval}分钟'})
    except Exception as e:
        logger.error(f"设置监控间隔失败: {e}")
        return jsonify({'success': False, 'message': f'设置失败: {str(e)}'}), 500