"""
推荐算法模块：热门推荐、个性化推荐、协同过滤推荐
"""

from collections import Counter
from sqlalchemy import func
from models import db, Restaurant, Favorite, History, Comment, User


class RecommendationEngine:
    """推荐引擎，提供三种推荐策略"""

    @staticmethod
    def hot_recommendations(limit=10):
        """
        热门推荐：热度 = 评分×0.5 + 收藏数×0.3 + 浏览量×0.2
        返回按热度降序排列的餐厅列表
        """
        restaurants = Restaurant.query.all()
        # 计算每家餐厅的热度，按热度排序
        scored = [(r, r.heat_score()) for r in restaurants]
        scored.sort(key=lambda x: x[1], reverse=True)
        return [r[0].to_dict() for r in scored[:limit]]

    @staticmethod
    def personalized_recommendations(user_id, limit=10):
        """
        个性化推荐：根据用户收藏和浏览历史统计偏好类型进行推荐
        1. 统计用户喜欢的美食类型
        2. 推荐同类型的餐厅（排除已收藏和已浏览的）
        """
        # 从收藏和浏览历史中收集用户接触过的餐厅类型
        fav_types = (
            db.session.query(Restaurant.type)
            .join(Favorite, Favorite.restaurant_id == Restaurant.id)
            .filter(Favorite.user_id == user_id)
            .all()
        )
        hist_types = (
            db.session.query(Restaurant.type)
            .join(History, History.restaurant_id == Restaurant.id)
            .filter(History.user_id == user_id)
            .all()
        )
        # 合并类型并计数，找出偏好类型
        all_types = [t[0] for t in fav_types + hist_types if t[0]]
        if not all_types:
            # 无历史数据：返回热门推荐
            return RecommendationEngine.hot_recommendations(limit)

        type_counter = Counter(all_types)
        preferred_type = type_counter.most_common(1)[0][0]

        # 获取用户已有餐厅ID，用于排除
        fav_ids = {
            r[0] for r in
            db.session.query(Favorite.restaurant_id).filter(Favorite.user_id == user_id).all()
        }
        hist_ids = {
            r[0] for r in
            db.session.query(History.restaurant_id).filter(History.user_id == user_id).all()
        }
        exclude_ids = fav_ids | hist_ids

        # 推荐同类型、未接触过的餐厅
        query = Restaurant.query.filter(Restaurant.type == preferred_type)
        if exclude_ids:
            query = query.filter(~Restaurant.id.in_(exclude_ids))
        recommended = query.order_by(Restaurant.score.desc()).limit(limit).all()

        # 如果推荐数量不足，用其他高评分餐厅补充
        if len(recommended) < limit:
            supplement = (
                Restaurant.query
                .filter(~Restaurant.id.in_(exclude_ids | {r.id for r in recommended}))
                .order_by(Restaurant.score.desc())
                .limit(limit - len(recommended))
                .all()
            )
            recommended.extend(supplement)

        return [r.to_dict() for r in recommended[:limit]]

    @staticmethod
    def collaborative_recommendations(user_id, limit=10):
        """
        协同过滤推荐：基于用户的协同过滤
        1. 找出与目标用户有相似收藏行为的其他用户
        2. 推荐那些相似用户收藏但目标用户没有收藏的餐厅
        """
        # 获取目标用户收藏的餐厅ID
        user_favs = {
            r[0] for r in
            db.session.query(Favorite.restaurant_id).filter(Favorite.user_id == user_id).all()
        }

        # 找出收藏了与目标用户相同餐厅的其他用户（相似用户）
        similar_users = (
            db.session.query(Favorite.user_id)
            .filter(
                Favorite.restaurant_id.in_(user_favs),
                Favorite.user_id != user_id,
            )
            .group_by(Favorite.user_id)
            .order_by(func.count(Favorite.restaurant_id).desc())
            .limit(20)
            .all()
        )
        similar_user_ids = [u[0] for u in similar_users]

        if not similar_user_ids:
            return RecommendationEngine.hot_recommendations(limit)

        # 获取相似用户收藏的餐厅（排除目标用户已收藏的）
        candidate_favs = (
            db.session.query(
                Favorite.restaurant_id,
                func.count(Favorite.user_id).label('cnt')
            )
            .filter(
                Favorite.user_id.in_(similar_user_ids),
                ~Favorite.restaurant_id.in_(user_favs) if user_favs else True,
            )
            .group_by(Favorite.restaurant_id)
            .order_by(func.count(Favorite.user_id).desc())
            .limit(limit)
            .all()
        )

        # 获取推荐餐厅详情
        candidate_ids = [c[0] for c in candidate_favs]
        if not candidate_ids:
            return RecommendationEngine.hot_recommendations(limit)

        recommended = (
            Restaurant.query
            .filter(Restaurant.id.in_(candidate_ids))
            .order_by(Restaurant.score.desc())
            .limit(limit)
            .all()
        )

        return [r.to_dict() for r in recommended]

    @staticmethod
    def search_restaurants(keyword='', food_type='', sort_by='score', user_lat=None, user_lng=None):
        """
        综合搜索：关键词搜索 + 美食分类筛选 + 排序
        """
        query = Restaurant.query

        # 关键词搜索（匹配名称、地址、描述）
        if keyword:
            like_pattern = f'%{keyword}%'
            query = query.filter(
                db.or_(
                    Restaurant.name.like(like_pattern),
                    Restaurant.address.like(like_pattern),
                    Restaurant.description.like(like_pattern),
                    Restaurant.type.like(like_pattern),
                )
            )

        # 美食分类筛选
        if food_type:
            query = query.filter(Restaurant.type == food_type)

        # 排序
        if sort_by == 'score':
            query = query.order_by(Restaurant.score.desc())
        elif sort_by == 'price':
            query = query.order_by(Restaurant.price.asc())
        elif sort_by == 'heat':
            # 热度排序需要全部取出再排
            pass

        restaurants = query.all()

        # 按距离排序（如果提供了用户坐标）
        if sort_by == 'distance' and user_lat is not None and user_lng is not None:

            def calc_distance(r):
                lat_diff = r.latitude - user_lat
                lng_diff = r.longitude - user_lng
                return lat_diff ** 2 + lng_diff ** 2

            restaurants.sort(key=calc_distance)

        return [r.to_dict() for r in restaurants]

    @staticmethod
    def get_food_types():
        """获取所有美食分类"""
        results = db.session.query(Restaurant.type).distinct().all()
        return [r[0] for r in results if r[0]]
