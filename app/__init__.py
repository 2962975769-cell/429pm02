from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_marshmallow import Marshmallow
from flask_cors import CORS
from config import Config

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
ma = Marshmallow()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    CORS(app)
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    ma.init_app(app)
    
    from app.routes.user import user_bp
    from app.routes.community import community_bp
    from app.routes.food import food_bp
    from app.routes.exchange import exchange_bp
    from app.routes.review import review_bp
    
    app.register_blueprint(user_bp, url_prefix='/api/users')
    app.register_blueprint(community_bp, url_prefix='/api/communities')
    app.register_blueprint(food_bp, url_prefix='/api/foods')
    app.register_blueprint(exchange_bp, url_prefix='/api/exchanges')
    app.register_blueprint(review_bp, url_prefix='/api/reviews')
    
    @app.route('/')
    def index():
        return {
            'name': '社区美食分享平台 API',
            'version': '1.0.0',
            'endpoints': {
                '用户认证': '/api/users',
                '社区管理': '/api/communities',
                '美食发布': '/api/foods',
                '交换请求': '/api/exchanges',
                '评价体系': '/api/reviews'
            }
        }
    
    return app
