USE sports_fitness_db;

-- 用户数据
INSERT INTO users (username, password, email, phone, real_name, gender, age, height, weight, fitness_goal, role, status, avatar, created_at) VALUES
('admin',       'pbkdf2:sha256:600000$salt$hash_placeholder_admin',  'admin@fitness.com',    '13800000001', '系统管理员', 'male',   30, 175.00, 70.00, '保持健康', 'admin', 'active', NULL, NOW()),
('coach_li',    'pbkdf2:sha256:600000$salt$hash_placeholder_coach1', 'coach_li@fitness.com',  '13800000002', '李教练',     'male',   35, 180.00, 78.00, '增肌塑形', 'coach', 'active', NULL, NOW()),
('coach_wang',  'pbkdf2:sha256:600000$salt$hash_placeholder_coach2', 'coach_wang@fitness.com','13800000003', '王教练',     'female', 28, 165.00, 55.00, '瑜伽健身', 'coach', 'active', NULL, NOW()),
('zhangsan',    'pbkdf2:sha256:600000$salt$hash_placeholder_user1',  'zhangsan@qq.com',       '13900000001', '张三',       'male',   22, 178.00, 75.00, '增肌增重', 'user',  'active', NULL, NOW()),
('lisi',        'pbkdf2:sha256:600000$salt$hash_placeholder_user2',  'lisi@qq.com',           '13900000002', '李四',       'female', 25, 162.00, 52.00, '减脂塑形', 'user',  'active', NULL, NOW()),
('wangwu',      'pbkdf2:sha256:600000$salt$hash_placeholder_user3',  'wangwu@qq.com',         '13900000003', '王五',       'male',   28, 182.00, 85.00, '力量训练', 'user',  'active', NULL, NOW()),
('zhaoliu',     'pbkdf2:sha256:600000$salt$hash_placeholder_user4',  'zhaoliu@qq.com',        '13900000004', '赵六',       'female', 30, 168.00, 58.00, '康复训练', 'user',  'active', NULL, NOW()),
('sunqi',       'pbkdf2:sha256:600000$salt$hash_placeholder_user5',  'sunqi@qq.com',          '13900000005', '孙七',       'male',   20, 175.00, 68.00, '综合体能', 'user',  'frozen', NULL, NOW());

-- 分类测试数据
INSERT INTO categories(name,sort,created_at) VALUES
('力量训练',1,NOW()),
('有氧减脂',2,NOW()),
('瑜伽拉伸',3,NOW()),
('康复健身',4,NOW());

-- 教学内容
INSERT INTO contents(category_id,title,content_type,content_text,cover_image,author,status,published_at,created_at) VALUES
(1,'新手深蹲标准教程','力量','深蹲入门动作讲解，保护膝盖','/static/img/squat.jpg','李教练','published',NOW(),NOW()),
(2,'30分钟居家燃脂操','有氧','无器械居家减脂','/static/img/cardio.jpg','王教练','published',NOW(),NOW()),
(3,'办公室肩颈瑜伽','瑜伽','缓解久坐肩颈酸痛','/static/img/yoga.jpg','王教练','published',NOW(),NOW());

-- 提问数据
INSERT INTO questions(user_id,title,content,is_top,status,created_at) VALUES
(4,'新手每天健身多久合适？','刚入门不知道训练时长',1,'normal',NOW()),
(5,'减脂期怎么吃碳水？','碳水会不会长胖',0,'normal',NOW());

-- 打卡数据
INSERT INTO checkins(user_id,checkin_date,exercise_type,duration,calories,created_at) VALUES
(4,'2026-07-01','深蹲',40,220,NOW()),
(5,'2026-07-02','慢跑',30,180,NOW());

-- 留言数据
INSERT INTO messages(user_id,content,audit_status,created_at) VALUES
(4,'教程很实用，希望多更新力量动作','wait',NOW()),
(6,'建议增加老年人康复训练内容','wait',NOW());