from .monitor import monitor_bp
from .platforms import platforms_bp
from .dingtalk import dingtalk_bp
from .logs import logs_bp

def register_blueprints(app):
    """注册所有蓝图"""
    app.register_blueprint(monitor_bp)
    app.register_blueprint(platforms_bp)
    app.register_blueprint(dingtalk_bp)
    app.register_blueprint(logs_bp)

def register_routes(app):
    """注册所有路由"""
    app.register_blueprint(monitor_bp)
    app.register_blueprint(platforms_bp)
    app.register_blueprint(dingtalk_bp)
    app.register_blueprint(logs_bp)