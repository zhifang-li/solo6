from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# 初始化数据库

db = SQLAlchemy()

# 短链接模型
class ShortLink(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original_url = db.Column(db.String(2048), nullable=False, index=True)
    short_code = db.Column(db.String(6), nullable=False, unique=True, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    visits = db.Column(db.Integer, nullable=False, default=0)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
