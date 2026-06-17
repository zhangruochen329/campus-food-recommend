"""
校园周边美食推荐系统 - 主应用入口
包含所有 Flask 路由：用户、餐厅、评论、收藏、推荐、地图
"""

import math
import requests
import json
from pathlib import Path
from functools import wraps
from datetime import datetime

from flask import (
    Flask, render_template, request, jsonify, session,
    redirect, url_for, flash, current_app,
)
from flask_login import (
    LoginManager, login_user, login_required,
    logout_user, current_user,
)
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

from config import config_map
from models import db, User, Restaurant, Comment, Favorite, History
from recommendation import RecommendationEngine

# 创建应用
app = Flask(__name__)
app.config.from_object(config_map['development'])
CORS(app, supports_credentials=True)

# 初始化扩展
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login_page'
login_manager.login_message = '请先登录后再访问此页面'


@login_manager.unauthorized_handler
def unauthorized():
    if request.path.startswith('/api/'):
        return api_response(code=401, message='请先登录'), 401
    return redirect(url_for('login_page'))


# ============================================
# Flask-Login 用户加载器
# ============================================

@login_manager.user_loader
def load_user(user_id):
    """根据用户ID加载用户对象"""
    return User.query.get(int(user_id))


# ============================================
# 工具函数
# ============================================

def api_response(data=None, code=200, message='success'):
    """统一 JSON 响应格式"""
    return jsonify({
        'code': code,
        'message': message,
        'data': data,
    })


def admin_required(fn):
    @wraps(fn)
    @login_required
    def wrapper(*args, **kwargs):
        if current_user.username != 'admin':
            return api_response(code=403, message='需要管理员权限'), 403
        return fn(*args, **kwargs)
    return wrapper


def restaurant_from_payload(restaurant=None):
    data = request.get_json() or {}
    if restaurant is None:
        restaurant = Restaurant()

    def to_float(value, default):
        try:
            if value is None or value == '':
                return default
            return float(value)
        except (TypeError, ValueError):
            return default

    def to_int(value, default):
        try:
            if value is None or value == '':
                return default
            return int(float(value))
        except (TypeError, ValueError):
            return default

    restaurant.name = data.get('name', restaurant.name or '').strip()
    restaurant.type = data.get('type', restaurant.type or '').strip()
    restaurant.address = data.get('address', restaurant.address or '').strip()
    restaurant.latitude = to_float(data.get('latitude'), restaurant.latitude or app.config['CAMPUS_LAT'])
    restaurant.longitude = to_float(data.get('longitude'), restaurant.longitude or app.config['CAMPUS_LNG'])
    restaurant.score = to_float(data.get('score'), restaurant.score or 0)
    restaurant.price = to_int(data.get('price'), restaurant.price or 0)
    restaurant.image = data.get('image', restaurant.image or '').strip()
    restaurant.description = data.get('description', restaurant.description or '').strip()
    restaurant.phone = data.get('phone', restaurant.phone or '').strip()
    restaurant.business_hours = data.get('business_hours', restaurant.business_hours or '').strip()
    restaurant.view_count = to_int(data.get('view_count'), restaurant.view_count or 0)
    return restaurant


def amap_request(url, params):
    """
    调用高德地图 API 的通用函数
    自动附加 API Key
    """
    params['key'] = current_app.config['AMAP_API_KEY']
    try:
        resp = requests.get(url, params=params, timeout=10)
        result = resp.json()
        if result.get('status') == '0' and result.get('info') == 'USERKEY_PLAT_NOMATCH':
            result['hint'] = '当前高德 Key 的平台类型不匹配。请在高德控制台使用 Web服务 Key 调用后端地理编码接口，或使用 Web端(JS API) Key + 安全密钥调用前端地图。'
        return result
    except requests.RequestException as e:
        return {'status': '0', 'info': str(e)}


def calculate_distance(lat1, lng1, lat2, lng2):
    """
    使用 Haversine 公式计算两点间距离（单位：公里）
    """
    R = 6371  # 地球半径（公里）
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2))
        * math.sin(dlng / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 2)


# ============================================
# 页面路由（返回 HTML 模板）
# ============================================

@app.route('/')
def index_page():
    """首页"""
    hot_list = RecommendationEngine.hot_recommendations(limit=8)
    food_types = RecommendationEngine.get_food_types()
    return render_template('index.html',
                           hot_list=hot_list,
                           food_types=food_types,
                           amap_key=app.config['AMAP_API_KEY'])


@app.route('/login')
def login_page():
    """登录页"""
    return render_template('login.html')


@app.route('/register')
def register_page():
    """注册页"""
    return render_template('register.html')


@app.route('/restaurants')
def restaurant_list_page():
    """餐厅列表页"""
    food_types = RecommendationEngine.get_food_types()
    return render_template('restaurant.html',
                           food_types=food_types,
                           amap_key=app.config['AMAP_API_KEY'])


@app.route('/restaurant/<int:restaurant_id>')
def restaurant_detail_page(restaurant_id):
    """餐厅详情页"""
    restaurant = Restaurant.query.get_or_404(restaurant_id)
    # 记录浏览
    restaurant.view_count = (restaurant.view_count or 0) + 1
    db.session.commit()
    return render_template('detail.html',
                           restaurant=restaurant,
                           amap_key=app.config['AMAP_API_KEY'])


@app.route('/map')
def map_page():
    """地图页"""
    return render_template('map.html',
                           amap_key=app.config['AMAP_API_KEY'],
                           campus_lat=app.config['CAMPUS_LAT'],
                           campus_lng=app.config['CAMPUS_LNG'],
                           campus_name=app.config['CAMPUS_NAME'])


@app.route('/ranking')
def ranking_page():
    """排行榜页"""
    return render_template('ranking.html',
                           amap_key=app.config['AMAP_API_KEY'])


@app.route('/profile')
@login_required
def profile_page():
    """个人中心页"""
    return render_template('profile.html')


# ============================================
# 用户 API
# ============================================

@app.route('/api/user/register', methods=['POST'])
def api_register():
    """
    用户注册
    POST JSON: { username, password, phone }
    """
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    phone = data.get('phone', '').strip()

    if not username or not password:
        return api_response(code=400, message='用户名和密码不能为空')

    if len(username) < 2 or len(username) > 50:
        return api_response(code=400, message='用户名长度应为 2-50 个字符')

    if len(password) < 6:
        return api_response(code=400, message='密码长度至少为 6 位')

    # 检查用户名是否已存在
    if User.query.filter_by(username=username).first():
        return api_response(code=400, message='该用户名已被注册')

    # 创建用户
    hashed_pw = generate_password_hash(password)
    user = User(username=username, password=hashed_pw, phone=phone)
    db.session.add(user)
    db.session.commit()

    return api_response(message='注册成功')


@app.route('/api/user/login', methods=['POST'])
def api_login():
    """
    用户登录
    POST JSON: { username, password }
    """
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return api_response(code=400, message='用户名和密码不能为空')

    user = User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password, password):
        return api_response(code=400, message='用户名或密码错误')

    login_user(user, remember=True)
    return api_response(data=user.to_dict(), message='登录成功')


@app.route('/api/user/logout', methods=['POST'])
@login_required
def api_logout():
    """退出登录"""
    logout_user()
    return api_response(message='已退出登录')


@app.route('/api/user/change_password', methods=['POST'])
@login_required
def api_change_password():
    """
    修改密码
    POST JSON: { old_password, new_password }
    """
    data = request.get_json() or {}
    old_pw = data.get('old_password', '').strip()
    new_pw = data.get('new_password', '').strip()

    if not old_pw or not new_pw:
        return api_response(code=400, message='请输入旧密码和新密码')

    if not check_password_hash(current_user.password, old_pw):
        return api_response(code=400, message='旧密码不正确')

    if len(new_pw) < 6:
        return api_response(code=400, message='新密码长度至少为 6 位')

    current_user.password = generate_password_hash(new_pw)
    db.session.commit()
    return api_response(message='密码修改成功')


@app.route('/api/user/info', methods=['GET'])
@login_required
def api_user_info():
    """获取当前用户信息"""
    return api_response(data=current_user.to_dict())


# ============================================
# 餐厅 API
# ============================================

@app.route('/api/restaurants', methods=['GET'])
def api_restaurants():
    """
    获取餐厅列表（支持搜索、筛选、排序、分页）
    Query: keyword, type, sort_by, page, per_page, lat, lng
    """
    keyword = request.args.get('keyword', '').strip()
    food_type = request.args.get('type', '').strip()
    sort_by = request.args.get('sort_by', 'score').strip()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    user_lat = request.args.get('lat', type=float)
    user_lng = request.args.get('lng', type=float)

    query = Restaurant.query

    # 关键词搜索
    if keyword:
        like = f'%{keyword}%'
        from sqlalchemy import or_
        query = query.filter(or_(
            Restaurant.name.like(like),
            Restaurant.address.like(like),
            Restaurant.description.like(like),
            Restaurant.type.like(like),
        ))

    # 分类筛选
    if food_type:
        query = query.filter(Restaurant.type == food_type)

    # 排序
    if sort_by == 'price':
        query = query.order_by(Restaurant.price.asc())
    elif sort_by == 'score':
        query = query.order_by(Restaurant.score.desc())
    # 热度排序和距离排序在后面处理

    # 分页
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    restaurants = pagination.items

    # 转为字典列表
    result_list = []
    for r in restaurants:
        item = r.to_dict()
        if user_lat is not None and user_lng is not None:
            item['distance'] = calculate_distance(
                user_lat, user_lng, r.latitude, r.longitude
            )
        else:
            item['distance'] = None
        result_list.append(item)

    # 按距离排序
    if sort_by == 'distance' and user_lat is not None and user_lng is not None:
        result_list.sort(key=lambda x: x['distance'] or 99999)

    # 按热度排序
    if sort_by == 'heat':
        for item in result_list:
            r = Restaurant.query.get(item['id'])
            item['heat'] = r.heat_score() if r else 0
        result_list.sort(key=lambda x: x.get('heat', 0), reverse=True)

    return api_response(data={
        'list': result_list,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages,
    })


@app.route('/api/restaurant/<int:restaurant_id>', methods=['GET'])
def api_restaurant_detail(restaurant_id):
    """获取餐厅详情"""
    r = Restaurant.query.get_or_404(restaurant_id)
    # 记录浏览历史
    if current_user.is_authenticated:
        # 更新最近一次浏览时间
        existing = History.query.filter_by(
            user_id=current_user.id, restaurant_id=restaurant_id
        ).first()
        if existing:
            existing.view_time = datetime.now()
        else:
            history = History(user_id=current_user.id, restaurant_id=restaurant_id)
            db.session.add(history)
        db.session.commit()

    # 增加浏览量
    r.view_count = (r.view_count or 0) + 1
    db.session.commit()

    # 获取评论列表
    comments = (
        Comment.query
        .filter_by(restaurant_id=restaurant_id)
        .order_by(Comment.created_at.desc())
        .all()
    )

    # 判断当前用户是否已收藏
    is_favorited = False
    if current_user.is_authenticated:
        is_favorited = Favorite.query.filter_by(
            user_id=current_user.id, restaurant_id=restaurant_id
        ).first() is not None

    data = r.to_dict()
    data['comments'] = [c.to_dict() for c in comments]
    data['is_favorited'] = is_favorited
    data['heat'] = r.heat_score()

    return api_response(data=data)


@app.route('/api/restaurants/food_types', methods=['GET'])
def api_food_types():
    """获取所有美食分类"""
    return api_response(data=RecommendationEngine.get_food_types())


# ============================================
# 评论 API
# ============================================

@app.route('/api/comment', methods=['POST'])
@login_required
def api_add_comment():
    """
    发布评论/评分
    POST JSON: { restaurant_id, content, score }
    """
    data = request.get_json() or {}
    restaurant_id = data.get('restaurant_id')
    content = data.get('content', '').strip()
    score = data.get('score', 0)

    if not restaurant_id:
        return api_response(code=400, message='缺少餐厅ID')

    restaurant = Restaurant.query.get(restaurant_id)
    if not restaurant:
        return api_response(code=400, message='餐厅不存在')

    if score < 0 or score > 5:
        return api_response(code=400, message='评分应在 0-5 之间')

    # 创建评论
    comment = Comment(
        user_id=current_user.id,
        restaurant_id=restaurant_id,
        content=content,
        score=score,
    )
    db.session.add(comment)

    # 更新餐厅评分（计算平均值）
    avg_result = db.session.query(db.func.avg(Comment.score)).filter(
        Comment.restaurant_id == restaurant_id
    ).scalar()
    restaurant.score = round(float(avg_result or 0), 1)

    db.session.commit()

    return api_response(data=comment.to_dict(), message='评论发表成功')


@app.route('/api/restaurant/<int:restaurant_id>/comments', methods=['GET'])
def api_get_comments(restaurant_id):
    """获取餐厅评论列表"""
    comments = (
        Comment.query
        .filter_by(restaurant_id=restaurant_id)
        .order_by(Comment.created_at.desc())
        .all()
    )
    return api_response(data=[c.to_dict() for c in comments])


# ============================================
# 收藏 API
# ============================================

@app.route('/api/favorite/add', methods=['POST'])
@login_required
def api_add_favorite():
    """
    收藏餐厅
    POST JSON: { restaurant_id }
    """
    data = request.get_json() or {}
    restaurant_id = data.get('restaurant_id')

    if not restaurant_id:
        return api_response(code=400, message='缺少餐厅ID')

    existing = Favorite.query.filter_by(
        user_id=current_user.id, restaurant_id=restaurant_id
    ).first()
    if existing:
        return api_response(code=400, message='已收藏过该餐厅')

    favorite = Favorite(user_id=current_user.id, restaurant_id=restaurant_id)
    db.session.add(favorite)
    db.session.commit()

    return api_response(message='收藏成功')


@app.route('/api/favorite/remove', methods=['POST'])
@login_required
def api_remove_favorite():
    """
    取消收藏
    POST JSON: { restaurant_id }
    """
    data = request.get_json() or {}
    restaurant_id = data.get('restaurant_id')

    favorite = Favorite.query.filter_by(
        user_id=current_user.id, restaurant_id=restaurant_id
    ).first()
    if favorite:
        db.session.delete(favorite)
        db.session.commit()

    return api_response(message='已取消收藏')


@app.route('/api/favorites', methods=['GET'])
@login_required
def api_favorites():
    """获取当前用户的收藏列表"""
    favorites = (
        Favorite.query
        .filter_by(user_id=current_user.id)
        .order_by(Favorite.created_at.desc())
        .all()
    )
    return api_response(data=[f.to_dict() for f in favorites])


# ============================================
# 推荐 API
# ============================================

@app.route('/api/recommend/hot', methods=['GET'])
def api_hot_recommend():
    """热门推荐"""
    limit = request.args.get('limit', 10, type=int)
    return api_response(data=RecommendationEngine.hot_recommendations(limit=limit))


@app.route('/api/recommend/personalized', methods=['GET'])
@login_required
def api_personalized_recommend():
    """个性化推荐（需要登录）"""
    limit = request.args.get('limit', 10, type=int)
    return api_response(
        data=RecommendationEngine.personalized_recommendations(current_user.id, limit=limit)
    )


@app.route('/api/recommend/collaborative', methods=['GET'])
@login_required
def api_collaborative_recommend():
    """协同过滤推荐（需要登录）"""
    limit = request.args.get('limit', 10, type=int)
    return api_response(
        data=RecommendationEngine.collaborative_recommendations(current_user.id, limit=limit)
    )


@app.route('/api/ranking', methods=['GET'])
def api_ranking():
    """
    排行榜（综合评分、人气、距离）
    """
    rank_type = request.args.get('type', 'score')
    limit = request.args.get('limit', 10, type=int)
    user_lat = request.args.get('lat', type=float)
    user_lng = request.args.get('lng', type=float)

    # 计算热度排行榜
    restaurants = Restaurant.query.all()
    result = []
    for r in restaurants:
        item = r.to_dict()
        item['heat'] = r.heat_score()
        if user_lat is not None and user_lng is not None:
            item['distance'] = calculate_distance(
                user_lat, user_lng, r.latitude, r.longitude
            )
        else:
            item['distance'] = calculate_distance(
                app.config['CAMPUS_LAT'], app.config['CAMPUS_LNG'],
                r.latitude, r.longitude
            )
        result.append(item)

    if rank_type == 'score':
        result.sort(key=lambda x: x['score'], reverse=True)
    elif rank_type == 'heat':
        result.sort(key=lambda x: x['heat'], reverse=True)
    elif rank_type == 'distance':
        result.sort(key=lambda x: x['distance'])

    return api_response(data=result[:limit])


# ============================================
# 高德地图 API 相关接口
# ============================================

@app.route('/api/map/geocode', methods=['GET'])
def api_geocode():
    """
    地理编码：地址 → 经纬度
    Query: address (地址)
    """
    address = request.args.get('address', '').strip()
    if not address:
        return api_response(code=400, message='请输入地址')

    result = amap_request(app.config['AMAP_GEOCODE_URL'], {'address': address})
    return api_response(data=result)


@app.route('/api/map/reverse_geocode', methods=['GET'])
def api_reverse_geocode():
    """
    逆地理编码：经纬度 → 地址
    Query: lat, lng
    """
    lat = request.args.get('lat')
    lng = request.args.get('lng')
    if not lat or not lng:
        return api_response(code=400, message='缺少经纬度参数')

    result = amap_request(app.config['AMAP_REVERSE_GEOCODE_URL'], {
        'location': f'{lng},{lat}'
    })
    return api_response(data=result)


@app.route('/api/map/poi_search', methods=['GET'])
def api_poi_search():
    """
    周边搜索：搜索指定位置附近的美食 POI
    Query: lat, lng, keyword, radius
    """
    lat = request.args.get('lat', type=float)
    lng = request.args.get('lng', type=float)
    keyword = request.args.get('keyword', '美食')
    radius = request.args.get('radius', 3000, type=int)

    if not lat or not lng:
        # 默认使用校园坐标
        lat = app.config['CAMPUS_LAT']
        lng = app.config['CAMPUS_LNG']

    result = amap_request(app.config['AMAP_POI_SEARCH_URL'], {
        'location': f'{lng},{lat}',
        'keywords': keyword,
        'radius': radius,
        'offset': 20,
        'page': 1,
        'extensions': 'all',
    })
    return api_response(data=result)


@app.route('/api/map/config', methods=['GET'])
def api_map_config():
    """获取前端地图初始化配置"""
    return api_response(data={
        'amap_key': app.config['AMAP_API_KEY'],
        'amap_security_js_code': app.config.get('AMAP_SECURITY_JS_CODE', ''),
        'campus_name': app.config['CAMPUS_NAME'],
        'campus_address': app.config.get('CAMPUS_ADDRESS', ''),
        'campus_lat': app.config['CAMPUS_LAT'],
        'campus_lng': app.config['CAMPUS_LNG'],
        'campus_radius': app.config['CAMPUS_RADIUS'],
    })


@app.route('/api/map/direction', methods=['GET'])
def api_direction():
    """
    路径规划：驾车导航
    Query: origin_lat, origin_lng, dest_lat, dest_lng
    """
    origin_lat = request.args.get('origin_lat')
    origin_lng = request.args.get('origin_lng')
    dest_lat = request.args.get('dest_lat')
    dest_lng = request.args.get('dest_lng')

    if not all([origin_lat, origin_lng, dest_lat, dest_lng]):
        return api_response(code=400, message='缺少起终点坐标')

    result = amap_request(app.config['AMAP_DIRECTION_URL'], {
        'origin': f'{origin_lng},{origin_lat}',
        'destination': f'{dest_lng},{dest_lat}',
        'extensions': 'all',
    })
    return api_response(data=result)


@app.route('/api/map/restaurants_nearby', methods=['GET'])
def api_restaurants_nearby():
    """
    获取地图上所有餐厅的坐标信息（用于在地图上打点）
    """
    restaurants = Restaurant.query.all()
    data = []
    for r in restaurants:
        data.append({
            'id': r.id,
            'name': r.name,
            'type': r.type,
            'latitude': r.latitude,
            'longitude': r.longitude,
            'score': r.score,
            'price': r.price,
            'address': r.address,
        })
    return api_response(data=data)


# ============================================
# 浏览历史 API
# ============================================

@app.route('/api/history', methods=['GET'])
@login_required
def api_history():
    """获取用户浏览历史"""
    history = (
        History.query
        .filter_by(user_id=current_user.id)
        .order_by(History.view_time.desc())
        .limit(20)
        .all()
    )
    return api_response(data=[h.to_dict() for h in history])


# ============================================
# 管理员 API
# ============================================

@app.route('/api/admin/restaurants', methods=['GET'])
@admin_required
def api_admin_restaurants():
    """管理员获取全部餐厅"""
    restaurants = Restaurant.query.order_by(Restaurant.id.desc()).all()
    return api_response(data=[r.to_dict() for r in restaurants])


@app.route('/api/admin/restaurants', methods=['POST'])
@admin_required
def api_admin_create_restaurant():
    """管理员新增餐厅"""
    restaurant = restaurant_from_payload()
    if not restaurant.name:
        return api_response(code=400, message='餐厅名称不能为空')
    db.session.add(restaurant)
    db.session.commit()
    return api_response(data=restaurant.to_dict(), message='新增成功')


@app.route('/api/admin/restaurants/<int:restaurant_id>', methods=['PUT'])
@admin_required
def api_admin_update_restaurant(restaurant_id):
    """管理员修改餐厅"""
    restaurant = Restaurant.query.get_or_404(restaurant_id)
    restaurant = restaurant_from_payload(restaurant)
    if not restaurant.name:
        return api_response(code=400, message='餐厅名称不能为空')
    db.session.commit()
    return api_response(data=restaurant.to_dict(), message='修改成功')


@app.route('/api/admin/restaurants/<int:restaurant_id>', methods=['DELETE'])
@admin_required
def api_admin_delete_restaurant(restaurant_id):
    """管理员删除餐厅"""
    restaurant = Restaurant.query.get_or_404(restaurant_id)
    Comment.query.filter_by(restaurant_id=restaurant_id).delete()
    Favorite.query.filter_by(restaurant_id=restaurant_id).delete()
    History.query.filter_by(restaurant_id=restaurant_id).delete()
    db.session.delete(restaurant)
    db.session.commit()
    return api_response(message='删除成功')


@app.route('/api/admin/users', methods=['GET'])
@admin_required
def api_admin_users():
    """管理员获取用户列表"""
    users = User.query.order_by(User.id.asc()).all()
    return api_response(data=[u.to_dict() for u in users])


@app.route('/api/admin/comments', methods=['GET'])
@admin_required
def api_admin_comments():
    """管理员获取评论列表"""
    comments = Comment.query.order_by(Comment.created_at.desc()).all()
    data = []
    for comment in comments:
        item = comment.to_dict()
        item['restaurantName'] = comment.restaurant.name if comment.restaurant else ''
        data.append(item)
    return api_response(data=data)


# ============================================
# 错误处理
# ============================================

@app.errorhandler(404)
def not_found(e):
    if request.path.startswith('/api/'):
        return api_response(code=404, message='接口不存在')
    return render_template('index.html'), 404


@app.errorhandler(500)
def server_error(e):
    db.session.rollback()
    if request.path.startswith('/api/'):
        return api_response(code=500, message='服务器内部错误')
    return render_template('index.html'), 500


# ============================================
# 数据库初始化：SQLite 模式下自动插入演示数据
# ============================================

def seed_demo_data():
    """SQLite 演示数据初始化"""
    from werkzeug.security import generate_password_hash

    # 演示用户
    if not User.query.first():
        db.session.add(User(
            username='demo', password=generate_password_hash('123456'), phone='13800138000'
        ))

    if not User.query.filter_by(username='admin').first():
        db.session.add(User(
            username='admin', password=generate_password_hash('123456'), phone='13800138001'
        ))

    if not User.query.filter_by(username='student1').first():
        db.session.add(User(
            username='student1', password=generate_password_hash('123456'), phone='13800138002'
        ))

    seed_file = Path(__file__).with_name('yantai_restaurants.json')
    if not Restaurant.query.first() and seed_file.exists():
        with seed_file.open('r', encoding='utf-8-sig') as f:
            restaurants = [Restaurant(**item) for item in json.load(f)]
        db.session.add_all(restaurants)
        db.session.commit()
        return

    # 餐厅数据
    if not Restaurant.query.first():
        restaurants = [
            Restaurant(name='蜀味川菜馆', type='川菜', address='海淀区颐和园路5号（距校园200m）',
                       latitude=39.9920, longitude=116.3120, score=4.5, price=45,
                       phone='010-62750001', business_hours='10:00-22:00', view_count=1200,
                       description='正宗川菜，麻辣鲜香，水煮鱼、麻婆豆腐是招牌菜，深受学生喜爱。'),
            Restaurant(name='樱花日式料理', type='日料', address='海淀区中关村大街11号（距校园350m）',
                       latitude=39.9940, longitude=116.3105, score=4.3, price=68,
                       phone='010-62750002', business_hours='11:00-21:30', view_count=980,
                       description='新鲜刺身、寿司拼盘，环境优雅，适合约会聚餐。'),
            Restaurant(name='麦香汉堡王', type='快餐', address='海淀区成府路28号（距校园150m）',
                       latitude=39.9915, longitude=116.3125, score=4.0, price=28,
                       phone='010-62750003', business_hours='07:00-23:00', view_count=1500,
                       description='美式快餐，汉堡薯条可乐套餐，出餐快，适合赶时间的同学。'),
            Restaurant(name='潮粤轩', type='粤菜', address='海淀区学院路15号（距校园500m）',
                       latitude=39.9960, longitude=116.3080, score=4.6, price=78,
                       phone='010-62750004', business_hours='09:00-22:00', view_count=860,
                       description='正宗广式烧腊、煲仔饭、虾饺皇，清淡鲜美。'),
            Restaurant(name='兰州拉面大王', type='面食', address='海淀区颐和园路12号（距校园100m）',
                       latitude=39.9925, longitude=116.3100, score=4.2, price=18,
                       phone='010-62750005', business_hours='06:00-22:00', view_count=2100,
                       description='西北风味，手工拉面，汤浓面劲道，经济实惠。'),
            Restaurant(name='海底捞火锅', type='火锅', address='海淀区中关村大街22号（距校园800m）',
                       latitude=39.9980, longitude=116.3150, score=4.7, price=100,
                       phone='010-62750006', business_hours='10:00-02:00', view_count=1800,
                       description='服务一流，锅底种类丰富，免费美甲、零食、水果。'),
            Restaurant(name='韩式石锅拌饭', type='韩料', address='海淀区成府路35号（距校园300m）',
                       latitude=39.9935, longitude=116.3140, score=4.1, price=35,
                       phone='010-62750007', business_hours='10:00-21:30', view_count=750,
                       description='正宗韩式料理，石锅拌饭、大酱汤、韩式炸鸡。'),
            Restaurant(name='阿香米线', type='小吃', address='海淀区颐和园路8号（距校园50m）',
                       latitude=39.9910, longitude=116.3115, score=4.4, price=22,
                       phone='010-62750008', business_hours='08:00-22:00', view_count=1600,
                       description='云南过桥米线，汤鲜料足，米线爽滑。'),
            Restaurant(name='必胜客欢乐餐厅', type='西餐', address='海淀区中关村大街30号（距校园600m）',
                       latitude=39.9970, longitude=116.3130, score=3.9, price=55,
                       phone='010-62750009', business_hours='10:30-22:30', view_count=900,
                       description='经典披萨、意面，环境舒适，适合聚餐。'),
            Restaurant(name='老北京炸酱面', type='面食', address='海淀区成府路10号（距校园200m）',
                       latitude=39.9905, longitude=116.3100, score=4.5, price=20,
                       phone='010-62750010', business_hours='06:30-21:00', view_count=1300,
                       description='地道北京味，炸酱面、豆汁儿、卤煮火烧，京味十足。'),
            Restaurant(name='湘味人家', type='湘菜', address='海淀区学院路20号（距校园450m）',
                       latitude=39.9950, longitude=116.3070, score=4.2, price=42,
                       phone='010-62750011', business_hours='10:00-22:00', view_count=680,
                       description='地道湖南菜，剁椒鱼头、小炒肉，香辣下饭。'),
            Restaurant(name='西域烧烤', type='烧烤', address='海淀区成府路45号（距校园400m）',
                       latitude=39.9945, longitude=116.3155, score=4.3, price=38,
                       phone='010-62750012', business_hours='16:00-02:00', view_count=1100,
                       description='新疆风味烧烤，羊肉串、大盘鸡，晚上撸串好去处。'),
            Restaurant(name='味千拉面', type='日料', address='海淀区中关村大街18号（距校园350m）',
                       latitude=39.9930, longitude=116.3090, score=3.8, price=32,
                       phone='010-62750013', business_hours='10:30-21:30', view_count=720,
                       description='日式拉面，豚骨汤底浓郁，溏心蛋一绝。'),
            Restaurant(name='川味小吃', type='小吃', address='海淀区颐和园路3号（距校园80m）',
                       latitude=39.9908, longitude=116.3120, score=4.0, price=15,
                       phone='010-62750014', business_hours='08:00-23:00', view_count=1900,
                       description='麻辣烫、酸辣粉、凉面，各种川味小吃应有尽有。'),
            Restaurant(name='星巴克咖啡', type='咖啡', address='海淀区成府路50号（距校园250m）',
                       latitude=39.9928, longitude=116.3145, score=4.3, price=35,
                       phone='010-62750015', business_hours='07:00-22:00', view_count=1400,
                       description='咖啡、茶饮、轻食，适合自习和聊天。'),
        ]
        db.session.add_all(restaurants)

    extra_restaurants = [
        ('青柠轻食', '轻食', 32, 4.4),
        ('椒麻鸡饭', '川湘菜', 24, 4.5),
        ('牛肉粉小馆', '面食', 22, 4.3),
        ('椰香咖喱饭', '东南亚菜', 35, 4.2),
        ('渔火烤鱼', '烤鱼', 68, 4.6),
        ('煎饼研究所', '小吃', 12, 4.1),
        ('冒椒火辣', '麻辣烫', 28, 4.4),
        ('饭团便利屋', '快餐', 18, 4.0),
        ('一碗馄饨', '面食', 16, 4.2),
        ('禾谷便当', '快餐', 26, 4.3),
        ('芝士焗饭铺', '西餐', 38, 4.2),
        ('冰城烤冷面', '小吃', 15, 4.1),
        ('豆花米线', '米线', 20, 4.4),
        ('东门小笼包', '早餐', 14, 4.3),
        ('南门麻辣烫', '麻辣烫', 25, 4.5),
        ('北街烘焙坊', '甜品', 30, 4.6),
        ('桂香螺蛳粉', '粉面', 23, 4.2),
    ]
    if Restaurant.query.count() < 32:
        current_count = Restaurant.query.count()
        for index, (name, food_type, price, score) in enumerate(extra_restaurants, start=1):
            if Restaurant.query.filter_by(name=name).first():
                continue
            db.session.add(Restaurant(
                name=name,
                type=food_type,
                address=f'大学城美食街{current_count + index}号，距校园{180 + index * 30}米',
                latitude=39.991 + index * 0.0004,
                longitude=116.310 + index * 0.00045,
                score=score,
                price=price,
                image=f'/static/images/restaurant{(index % 10) + 1}.jpg',
                phone=f'010-6288{index:04d}',
                business_hours='09:00-22:30',
                view_count=600 + index * 75,
                description=f'{name}主打{food_type}，适合课间简餐、社团聚餐和晚自习后的轻松补给。'
            ))

    db.session.commit()


# ============================================
# 启动入口
# ============================================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_demo_data()
    app.run(host='0.0.0.0', port=5000, debug=True)
