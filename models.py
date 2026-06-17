"""
数据库模型定义：User、Restaurant、Comment、Favorite、History
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

# 全局数据库实例
db = SQLAlchemy()


class User(db.Model, UserMixin):
    """用户表"""
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='用户ID')
    username = db.Column(db.String(50), unique=True, nullable=False, comment='用户名')
    password = db.Column(db.String(255), nullable=False, comment='密码（加密存储）')
    phone = db.Column(db.String(11), default='', comment='手机号')

    # 关系：用户发表的评论、收藏、浏览记录
    comments = db.relationship('Comment', backref='user', lazy='dynamic')
    favorites = db.relationship('Favorite', backref='user', lazy='dynamic')
    histories = db.relationship('History', backref='user', lazy='dynamic')

    def to_dict(self):
        """转为字典（不含密码）"""
        return {
            'id': self.id,
            'username': self.username,
            'phone': self.phone,
            'role': 'admin' if self.username == 'admin' else 'user',
        }


class Restaurant(db.Model):
    """餐厅表"""
    __tablename__ = 'restaurant'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='餐厅ID')
    name = db.Column(db.String(100), nullable=False, comment='餐厅名称')
    type = db.Column(db.String(50), default='', comment='美食分类（如川菜、日料、快餐）')
    address = db.Column(db.String(255), default='', comment='地址')
    latitude = db.Column(db.Float, default=0, comment='纬度')
    longitude = db.Column(db.Float, default=0, comment='经度')
    score = db.Column(db.Float, default=0, comment='平均评分（0-5）')
    price = db.Column(db.Integer, default=0, comment='人均价格（元）')
    image = db.Column(db.String(255), default='', comment='餐厅图片URL')
    description = db.Column(db.Text, default='', comment='餐厅描述')
    phone = db.Column(db.String(20), default='', comment='餐厅电话')
    business_hours = db.Column(db.String(100), default='', comment='营业时间')
    view_count = db.Column(db.Integer, default=0, comment='浏览量')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')

    # 关系
    comments = db.relationship('Comment', backref='restaurant', lazy='dynamic')
    favorites = db.relationship('Favorite', backref='restaurant', lazy='dynamic')
    histories = db.relationship('History', backref='restaurant', lazy='dynamic')

    def to_dict(self):
        """转为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'address': self.address,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'score': round(self.score, 1) if self.score else 0,
            'price': self.price,
            'image': self.image,
            'description': self.description,
            'phone': self.phone,
            'business_hours': self.business_hours,
            'view_count': self.view_count,
            'favorite_count': self.favorites.count(),
            'comment_count': self.comments.count(),
        }

    def heat_score(self):
        """
        热度计算：评分×0.5 + 收藏数×0.3 + 浏览量×0.2
        """
        fav_count = self.favorites.count()
        return round(self.score * 0.5 + fav_count * 0.3 + self.view_count * 0.2, 2)


class Comment(db.Model):
    """评论表"""
    __tablename__ = 'comment'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='评论ID')
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, comment='用户ID')
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurant.id'), nullable=False, comment='餐厅ID')
    content = db.Column(db.Text, default='', comment='评论内容')
    score = db.Column(db.Float, default=0, comment='评分（0-5）')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='评论时间')

    def to_dict(self):
        """转为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username if self.user else '',
            'restaurant_id': self.restaurant_id,
            'content': self.content,
            'score': self.score,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else '',
        }


class Favorite(db.Model):
    """收藏表"""
    __tablename__ = 'favorite'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='收藏ID')
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, comment='用户ID')
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurant.id'), nullable=False, comment='餐厅ID')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='收藏时间')

    # 联合唯一索引，防止重复收藏
    __table_args__ = (
        db.UniqueConstraint('user_id', 'restaurant_id', name='uq_user_restaurant_favorite'),
    )

    def to_dict(self):
        """转为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'restaurant_id': self.restaurant_id,
            'restaurant': self.restaurant.to_dict() if self.restaurant else {},
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else '',
        }


class History(db.Model):
    """浏览历史表"""
    __tablename__ = 'history'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='历史ID')
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, comment='用户ID')
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurant.id'), nullable=False, comment='餐厅ID')
    view_time = db.Column(db.DateTime, default=datetime.now, comment='浏览时间')

    def to_dict(self):
        """转为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'restaurant_id': self.restaurant_id,
            'restaurant': self.restaurant.to_dict() if self.restaurant else {},
            'view_time': self.view_time.strftime('%Y-%m-%d %H:%M') if self.view_time else '',
        }
