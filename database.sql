-- ============================================
-- 校园周边美食推荐系统 - 数据库建表 SQL
-- ============================================

CREATE DATABASE IF NOT EXISTS food_recommend
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE food_recommend;

-- 用户表
CREATE TABLE IF NOT EXISTS `user` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '用户ID',
  `username` VARCHAR(50) NOT NULL COMMENT '用户名',
  `password` VARCHAR(255) NOT NULL COMMENT '密码（加密存储）',
  `phone` VARCHAR(11) DEFAULT '' COMMENT '手机号',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- 餐厅表
CREATE TABLE IF NOT EXISTS `restaurant` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '餐厅ID',
  `name` VARCHAR(100) NOT NULL COMMENT '餐厅名称',
  `type` VARCHAR(50) DEFAULT '' COMMENT '美食分类',
  `address` VARCHAR(255) DEFAULT '' COMMENT '地址',
  `latitude` DOUBLE DEFAULT 0 COMMENT '纬度',
  `longitude` DOUBLE DEFAULT 0 COMMENT '经度',
  `score` DOUBLE DEFAULT 0 COMMENT '平均评分（0-5）',
  `price` INT DEFAULT 0 COMMENT '人均价格（元）',
  `image` VARCHAR(255) DEFAULT '' COMMENT '餐厅图片URL',
  `description` TEXT COMMENT '餐厅描述',
  `phone` VARCHAR(20) DEFAULT '' COMMENT '餐厅电话',
  `business_hours` VARCHAR(100) DEFAULT '' COMMENT '营业时间',
  `view_count` INT DEFAULT 0 COMMENT '浏览量',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_type` (`type`),
  KEY `idx_score` (`score`),
  KEY `idx_price` (`price`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='餐厅表';

-- 评论表
CREATE TABLE IF NOT EXISTS `comment` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '评论ID',
  `user_id` INT NOT NULL COMMENT '用户ID',
  `restaurant_id` INT NOT NULL COMMENT '餐厅ID',
  `content` TEXT COMMENT '评论内容',
  `score` DOUBLE DEFAULT 0 COMMENT '评分（0-5）',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '评论时间',
  PRIMARY KEY (`id`),
  KEY `idx_restaurant_id` (`restaurant_id`),
  KEY `idx_user_id` (`user_id`),
  CONSTRAINT `fk_comment_user` FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_comment_restaurant` FOREIGN KEY (`restaurant_id`) REFERENCES `restaurant`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='评论表';

-- 收藏表
CREATE TABLE IF NOT EXISTS `favorite` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '收藏ID',
  `user_id` INT NOT NULL COMMENT '用户ID',
  `restaurant_id` INT NOT NULL COMMENT '餐厅ID',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '收藏时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_user_restaurant` (`user_id`, `restaurant_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_restaurant_id` (`restaurant_id`),
  CONSTRAINT `fk_favorite_user` FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_favorite_restaurant` FOREIGN KEY (`restaurant_id`) REFERENCES `restaurant`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='收藏表';

-- 浏览历史表
CREATE TABLE IF NOT EXISTS `history` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '历史ID',
  `user_id` INT NOT NULL COMMENT '用户ID',
  `restaurant_id` INT NOT NULL COMMENT '餐厅ID',
  `view_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '浏览时间',
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_restaurant_id` (`restaurant_id`),
  CONSTRAINT `fk_history_user` FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_history_restaurant` FOREIGN KEY (`restaurant_id`) REFERENCES `restaurant`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='浏览历史表';

-- ============================================
-- 初始化模拟餐厅数据（北京大学周边）
-- ============================================

INSERT INTO `restaurant` (`name`, `type`, `address`, `latitude`, `longitude`, `score`, `price`, `image`, `description`, `phone`, `business_hours`, `view_count`) VALUES
('蜀味川菜馆', '川菜', '海淀区颐和园路5号（距校园200m）', 39.9920, 116.3120, 4.5, 45, '/static/images/restaurant1.jpg', '正宗川菜，麻辣鲜香，水煮鱼、麻婆豆腐是招牌菜，深受学生喜爱。', '010-62750001', '10:00-22:00', 1200),
('樱花日式料理', '日料', '海淀区中关村大街11号（距校园350m）', 39.9940, 116.3105, 4.3, 68, '/static/images/restaurant2.jpg', '新鲜刺身、寿司拼盘，环境优雅，适合约会聚餐。', '010-62750002', '11:00-21:30', 980),
('麦香汉堡王', '快餐', '海淀区成府路28号（距校园150m）', 39.9915, 116.3125, 4.0, 28, '/static/images/restaurant3.jpg', '美式快餐，汉堡薯条可乐套餐，出餐快，适合赶时间的同学。', '010-62750003', '07:00-23:00', 1500),
('潮粤轩', '粤菜', '海淀区学院路15号（距校园500m）', 39.9960, 116.3080, 4.6, 78, '/static/images/restaurant4.jpg', '正宗广式烧腊、煲仔饭、虾饺皇，清淡鲜美。', '010-62750004', '09:00-22:00', 860),
('兰州拉面大王', '面食', '海淀区颐和园路12号（距校园100m）', 39.9925, 116.3100, 4.2, 18, '/static/images/restaurant5.jpg', '西北风味，手工拉面，汤浓面劲道，经济实惠。', '010-62750005', '06:00-22:00', 2100),
('海底捞火锅', '火锅', '海淀区中关村大街22号（距校园800m）', 39.9980, 116.3150, 4.7, 100, '/static/images/restaurant6.jpg', '服务一流，锅底种类丰富，免费美甲、零食、水果。', '010-62750006', '10:00-02:00', 1800),
('韩式石锅拌饭', '韩料', '海淀区成府路35号（距校园300m）', 39.9935, 116.3140, 4.1, 35, '/static/images/restaurant7.jpg', '正宗韩式料理，石锅拌饭、大酱汤、韩式炸鸡。', '010-62750007', '10:00-21:30', 750),
('阿香米线', '小吃', '海淀区颐和园路8号（距校园50m）', 39.9910, 116.3115, 4.4, 22, '/static/images/restaurant8.jpg', '云南过桥米线，汤鲜料足，米线爽滑。', '010-62750008', '08:00-22:00', 1600),
('必胜客欢乐餐厅', '西餐', '海淀区中关村大街30号（距校园600m）', 39.9970, 116.3130, 3.9, 55, '/static/images/restaurant9.jpg', '经典披萨、意面，环境舒适，适合聚餐。', '010-62750009', '10:30-22:30', 900),
('老北京炸酱面', '面食', '海淀区成府路10号（距校园200m）', 39.9905, 116.3100, 4.5, 20, '/static/images/restaurant10.jpg', '地道北京味，炸酱面、豆汁儿、卤煮火烧，京味十足。', '010-62750010', '06:30-21:00', 1300),
('湘味人家', '湘菜', '海淀区学院路20号（距校园450m）', 39.9950, 116.3070, 4.2, 42, '/static/images/restaurant1.jpg', '地道湖南菜，剁椒鱼头、小炒肉，香辣下饭。', '010-62750011', '10:00-22:00', 680),
('西域烧烤', '烧烤', '海淀区成府路45号（距校园400m）', 39.9945, 116.3155, 4.3, 38, '/static/images/restaurant2.jpg', '新疆风味烧烤，羊肉串、大盘鸡，晚上撸串好去处。', '010-62750012', '16:00-02:00', 1100),
('味千拉面', '日料', '海淀区中关村大街18号（距校园350m）', 39.9930, 116.3090, 3.8, 32, '/static/images/restaurant3.jpg', '日式拉面，豚骨汤底浓郁，溏心蛋一绝。', '010-62750013', '10:30-21:30', 720),
('川味小吃', '小吃', '海淀区颐和园路3号（距校园80m）', 39.9908, 116.3120, 4.0, 15, '/static/images/restaurant4.jpg', '麻辣烫、酸辣粉、凉面，各种川味小吃应有尽有。', '010-62750014', '08:00-23:00', 1900),
('星巴克咖啡', '咖啡', '海淀区成府路50号（距校园250m）', 39.9928, 116.3145, 4.3, 35, '/static/images/restaurant5.jpg', '咖啡、茶饮、轻食，适合自习和聊天。', '010-62750015', '07:00-22:00', 1400);
