-- =============================================================================
-- 体育健身指导平台 - 测试数据
-- =============================================================================
-- 执行方式: mysql -u root -p sports_fitness_db < db/test_data.sql
--          或在 MySQL 命令行中: USE sports_fitness_db; SOURCE db/test_data.sql;
-- =============================================================================

USE sports_fitness_db;

-- ---------------------------------------------------------------
-- 1. users - 插入测试用户（密码均为明文 "123456" 的哈希值）
-- ---------------------------------------------------------------
-- 注意：以下密码为 werkzeug generate_password_hash("123456") 的结果
-- 实际使用时请用 Python hashlib 或 werkzeug 加密后替换
INSERT INTO users (username, password, email, phone, real_name, gender, age, height, weight, fitness_goal, role, status, avatar) VALUES
('admin',       'pbkdf2:sha256:600000$salt$hash_placeholder_admin',  'admin@fitness.com',    '13800000001', '系统管理员', 'male',   30, 175.00, 70.00, '保持健康', 'admin', 'active', NULL),
('coach_li',    'pbkdf2:sha256:600000$salt$hash_placeholder_coach1', 'coach_li@fitness.com',  '13800000002', '李教练',     'male',   35, 180.00, 78.00, '增肌塑形', 'coach', 'active', NULL),
('coach_wang',  'pbkdf2:sha256:600000$salt$hash_placeholder_coach2', 'coach_wang@fitness.com','13800000003', '王教练',     'female', 28, 165.00, 55.00, '瑜伽健身', 'coach', 'active', NULL),
('zhangsan',    'pbkdf2:sha256:600000$salt$hash_placeholder_user1',  'zhangsan@qq.com',       '13900000001', '张三',       'male',   22, 178.00, 75.00, '增肌增重', 'user',  'active', NULL),
('lisi',        'pbkdf2:sha256:600000$salt$hash_placeholder_user2',  'lisi@qq.com',           '13900000002', '李四',       'female', 25, 162.00, 52.00, '减脂塑形', 'user',  'active', NULL),
('wangwu',      'pbkdf2:sha256:600000$salt$hash_placeholder_user3',  'wangwu@qq.com',         '13900000003', '王五',       'male',   28, 182.00, 85.00, '力量训练', 'user',  'active', NULL),
('zhaoliu',     'pbkdf2:sha256:600000$salt$hash_placeholder_user4',  'zhaoliu@qq.com',        '13900000004', '赵六',       'female', 30, 168.00, 58.00, '康复训练', 'user',  'active', NULL),
('sunqi',       'pbkdf2:sha256:600000$salt$hash_placeholder_user5',  'sunqi@qq.com',          '13900000005', '孙七',       'male',   20, 175.00, 68.00, '综合体能', 'user',  'frozen', NULL);


-- ---------------------------------------------------------------
-- 2. categories - 插入健身分类
-- ---------------------------------------------------------------
INSERT INTO categories (name, description, sort_order, status) VALUES
('球类运动', '篮球、足球、羽毛球、乒乓球等球类运动教程', 10, 'active'),
('力量训练', '哑铃、杠铃、自重力量训练指导', 9, 'active'),
('有氧运动', '跑步、游泳、跳绳、骑车等有氧减脂运动', 8, 'active'),
('康复训练', '运动损伤康复、体态矫正、理疗恢复', 7, 'active'),
('瑜伽普拉提', '瑜伽体式、普拉提核心训练、冥想放松', 6, 'active'),
('营养饮食', '健身饮食搭配、营养补充、减脂增肌食谱', 5, 'active');


-- ---------------------------------------------------------------
-- 3. contents - 插入教学内容
-- ---------------------------------------------------------------
INSERT INTO contents (category_id, title, content_type, cover_image, video_url, content_text, description, author, view_count, favorite_count, like_count, status, published_at) VALUES
(1, '篮球基础运球教学', 'video', '/static/uploads/defaults/basketball.jpg', '/static/uploads/videos/basketball_dribble.mp4', '<p>本期视频教你篮球基础运球技巧，包括原地运球、行进间运球、变向运球等。</p>', '从零开始学篮球运球，适合初学者', '李教练', 1520, 35, 128, 'published', '2025-03-01 10:00:00'),
(1, '羽毛球正手杀球技巧', 'article', '/static/uploads/defaults/badminton.jpg', NULL, '<h2>正手杀球要领</h2><p>正手杀球是羽毛球中最重要的进攻技术之一...</p>', '羽毛球杀球技术详解', '王教练', 890, 22, 67, 'published', '2025-03-05 14:30:00'),
(2, '哑铃卧推标准动作指南', 'article', '/static/uploads/defaults/dumbbell.jpg', NULL, '<h2>哑铃卧推</h2><p>哑铃卧推是锻炼胸肌的经典动作...</p>', '哑铃卧推从入门到进阶完整指南', '李教练', 2300, 56, 189, 'published', '2025-02-15 09:00:00'),
(2, '引体向上零基础突破教程', 'video', '/static/uploads/defaults/pullup.jpg', '/static/uploads/videos/pullup_tutorial.mp4', '<p>一个都做不了？没关系，跟着我的方法循序渐进...</p>', '从0到1学会引体向上', '李教练', 4200, 98, 356, 'published', '2025-01-20 08:00:00'),
(3, '5公里跑步训练计划（8周）', 'article', '/static/uploads/defaults/running.jpg', NULL, '<h2>8周从零到5公里</h2><p>第1周：快走+慢跑交替...</p>', '零基础到轻松跑完5公里', '王教练', 3100, 78, 245, 'published', '2025-02-01 11:00:00'),
(3, 'HIIT高效燃脂训练（20分钟）', 'video', '/static/uploads/defaults/hiit.jpg', '/static/uploads/videos/hiit_20min.mp4', '<p>20分钟HIIT训练，燃脂效率是普通有氧的3倍...</p>', '每天20分钟高效燃脂', '李教练', 5600, 134, 478, 'published', '2025-01-10 07:00:00'),
(4, '跑步膝的预防与康复训练', 'article', '/static/uploads/defaults/knee_rehab.jpg', NULL, '<h2>跑步膝（髌骨股骨疼痛综合征）</h2><p>跑步膝是跑者最常见的损伤之一...</p>', '告别跑步膝，科学康复指南', '王教练', 1100, 45, 89, 'published', '2025-03-10 16:00:00'),
(5, '初学者瑜伽入门 - 拜日式A', 'video', '/static/uploads/defaults/yoga.jpg', '/static/uploads/videos/sun_salutation.mp4', '<p>拜日式A是最基础的瑜伽序列，适合每天早晨练习...</p>', '10分钟晨间瑜伽，开启活力一天', '王教练', 1800, 67, 201, 'published', '2025-02-20 06:30:00'),
(6, '健身增肌饮食公式', 'article', '/static/uploads/defaults/diet.jpg', NULL, '<h2>增肌饮食三大要素</h2><p>蛋白质：每公斤体重1.6-2.2克...</p>', '科学计算你的增肌饮食配比', '李教练', 2700, 88, 312, 'published', '2025-03-15 12:00:00'),
(2, '杠铃深蹲完整教学（草稿）', 'article', NULL, NULL, '<p>待完善...</p>', '杠铃深蹲技术细节', '李教练', 0, 0, 0, 'draft', NULL);


-- ---------------------------------------------------------------
-- 4. favorites - 插入收藏数据
-- ---------------------------------------------------------------
INSERT INTO favorites (user_id, content_id) VALUES
(4, 1), (4, 3), (4, 6),   -- 张三收藏了3篇
(5, 2), (5, 4), (5, 6), (5, 9),  -- 李四收藏了4篇
(6, 4), (6, 6),            -- 王五收藏了2篇
(7, 5), (7, 8);            -- 赵六收藏了2篇


-- ---------------------------------------------------------------
-- 5. likes - 插入点赞数据
-- ---------------------------------------------------------------
INSERT INTO likes (user_id, content_id) VALUES
(4, 1), (4, 3), (4, 6), (4, 9),
(5, 2), (5, 4), (5, 6),
(6, 4), (6, 6), (6, 8),
(7, 3), (7, 5), (7, 9),
(8, 6), (8, 4);


-- ---------------------------------------------------------------
-- 6. questions - 插入问答数据
-- ---------------------------------------------------------------
INSERT INTO questions (user_id, title, content, category_id, view_count, answer_count, is_top, status) VALUES
(4, '新手健身应该从哪些动作开始？', '我是健身小白，刚办了健身卡，不知道该从哪些动作练起，求指导！', 2, 850, 3, 1, 'normal'),
(5, '跑步膝盖疼怎么办？', '每次跑步超过3公里左膝盖外侧就开始疼，休息几天就好，跑了又疼，怎么办？', 4, 620, 2, 1, 'normal'),
(6, '增肌期每天需要吃多少蛋白质？', '体重75kg，每周力量训练5次，请问每天需要摄入多少蛋白质？', 6, 430, 2, 0, 'normal'),
(7, '女生练器械会变壮吗？', '想去力量区但怕练成金刚芭比，女生该怎么练？', 2, 1200, 3, 0, 'normal'),
(8, 'HIIT和有氧哪个减脂效果更好？', '想在2个月内减10斤，选HIIT还是慢跑更好？', 3, 980, 1, 0, 'normal'),
(4, '健身后肌肉酸痛怎么快速恢复？', '每次练完腿第二天走路都困难，有什么方法能加速恢复吗？', 2, 350, 0, 0, 'normal');


-- ---------------------------------------------------------------
-- 7. answers - 插入回复数据
-- ---------------------------------------------------------------
INSERT INTO answers (question_id, user_id, content, is_best, status) VALUES
(1, 2, '建议从复合动作开始：深蹲、卧推、硬拉、引体向上、划船。先用空杆或轻重量练习动作模式，确保姿势标准后再加重。每周3次全身训练即可。', 1, 'normal'),
(1, 3, '补充一点：刚开始一定要重视热身和拉伸，建议找教练带几节课，把基本动作学会后再自己练，避免受伤。', 0, 'normal'),
(1, 6, '我也是从零开始的，练了3个月已经能看到变化了。坚持下去！', 0, 'normal'),
(2, 3, '跑步膝常见原因是臀中肌力量不足和跑姿问题。建议：1）暂停跑步2周；2）加强臀中肌（蚌式开合、侧卧抬腿）；3）检查跑鞋是否合适；4）逐步恢复，每周增加不超过10%的跑量。', 1, 'normal'),
(2, 2, '可以试试游泳或骑车替代跑步，对膝盖压力小很多。', 0, 'normal'),
(3, 2, '增肌期蛋白质推荐摄入量为每公斤体重1.6-2.2克。以75kg计算，每天需要120-165克蛋白质。分配到每餐约30-40克。优先选择鸡胸肉、牛肉、鸡蛋、鱼虾、蛋白粉等优质蛋白来源。', 1, 'normal'),
(3, 3, '同时注意碳水也很重要，训练后的碳水补充能促进蛋白质合成。', 0, 'normal'),
(4, 3, '女生练器械不会变壮！女性睾酮水平仅为男性的1/15-1/20，很难长成大块肌肉。力量训练只会让你线条更好、更紧致。建议大胆去力量区！', 0, 'normal'),
(4, 5, '我也是女生，练了半年力量训练，体重没变但衣服小了一号，线条好看了很多。', 0, 'normal'),
(4, 2, '推荐先从固定器械开始（leg press、lat pulldown等），等动作模式稳定后再转自由重量。', 0, 'normal'),
(5, 2, 'HIIT和慢跑各有优势。HIIT燃脂效率高（后燃效应持续24-48小时），但强度大不适合每天做；慢跑可持续性好，适合长期坚持。建议：每周3次HIIT + 2次慢跑，配合饮食控制效果最好。', 1, 'normal');


-- ---------------------------------------------------------------
-- 8. checkins - 插入打卡数据
-- ---------------------------------------------------------------
INSERT INTO checkins (user_id, checkin_date, exercise_type, duration, calories, note) VALUES
(4, '2025-07-01', '力量训练', 60, 350, '胸肌+三头肌训练'),
(4, '2025-07-02', '跑步', 30, 280, '慢跑5公里'),
(4, '2025-07-03', '力量训练', 50, 300, '背部+二头肌训练'),
(4, '2025-07-04', 'HIIT', 20, 250, '20分钟高强度间歇'),
(4, '2025-07-05', '休息', 0, 0, '今日休息'),
(4, '2025-07-06', '力量训练', 65, 380, '腿部训练（深蹲+硬拉）'),
(5, '2025-07-01', '瑜伽', 45, 180, '晨间瑜伽拜日式'),
(5, '2025-07-02', '跑步', 40, 320, '慢跑6公里'),
(5, '2025-07-03', '游泳', 60, 400, '蛙泳30圈'),
(5, '2025-07-04', '瑜伽', 45, 180, '哈他瑜伽'),
(6, '2025-07-01', '力量训练', 70, 420, '推拉腿训练日'),
(6, '2025-07-03', '力量训练', 65, 390, '胸部重点训练'),
(6, '2025-07-05', '跑步', 25, 230, '3公里恢复跑');


-- ---------------------------------------------------------------
-- 9. messages - 插入留言数据
-- ---------------------------------------------------------------
INSERT INTO messages (user_id, content, status, reply_content, replied_at) VALUES
(4, '平台内容很丰富，学到了很多健身知识！', 'approved', '感谢您的支持，我们会继续努力！', '2025-07-02 10:00:00'),
(5, '希望能增加更多关于运动康复的内容', 'approved', '收到建议，已安排康复系列教程制作中。', '2025-07-03 14:00:00'),
(6, '请问有App版本吗？', 'approved', NULL, NULL),
(7, '打卡功能能不能增加自动统计周报？', 'pending', NULL, NULL),
(8, '违规内容测试留言', 'rejected', '该留言不符合社区规范', '2025-07-04 09:00:00');


-- ---------------------------------------------------------------
-- 10. logs - 插入操作日志
-- ---------------------------------------------------------------
INSERT INTO logs (user_id, action, target_type, target_id, detail, ip_address) VALUES
(1, '登录系统', 'system', NULL, '管理员登录后台', '127.0.0.1'),
(1, '发布内容', 'content', 1, '发布了教学内容《篮球基础运球教学》', '127.0.0.1'),
(1, '发布内容', 'content', 4, '发布了教学内容《引体向上零基础突破教程》', '127.0.0.1'),
(1, '审核留言', 'message', 1, '通过了用户 zhangsan 的留言', '127.0.0.1'),
(1, '审核留言', 'message', 5, '驳回了用户 sunqi 的违规留言', '127.0.0.1'),
(1, '删除问答', 'question', NULL, '删除了一条违规问答', '127.0.0.1'),
(1, '冻结用户', 'user', 8, '因违规发言冻结用户 sunqi 的账户', '127.0.0.1'),
(1, '内容下架', 'content', 10, '下架了未完成的草稿内容', '127.0.0.1');


-- ---------------------------------------------------------------
-- 验证数据
-- ---------------------------------------------------------------
SELECT '================================================' AS '';
SELECT '  测试数据插入完成！' AS message;
SELECT CONCAT('  users: ', (SELECT COUNT(*) FROM users), ' 条') AS '';
SELECT CONCAT('  categories: ', (SELECT COUNT(*) FROM categories), ' 条') AS '';
SELECT CONCAT('  contents: ', (SELECT COUNT(*) FROM contents), ' 条') AS '';
SELECT CONCAT('  favorites: ', (SELECT COUNT(*) FROM favorites), ' 条') AS '';
SELECT CONCAT('  likes: ', (SELECT COUNT(*) FROM likes), ' 条') AS '';
SELECT CONCAT('  questions: ', (SELECT COUNT(*) FROM questions), ' 条') AS '';
SELECT CONCAT('  answers: ', (SELECT COUNT(*) FROM answers), ' 条') AS '';
SELECT CONCAT('  checkins: ', (SELECT COUNT(*) FROM checkins), ' 条') AS '';
SELECT CONCAT('  messages: ', (SELECT COUNT(*) FROM messages), ' 条') AS '';
SELECT CONCAT('  logs: ', (SELECT COUNT(*) FROM logs), ' 条') AS '';
SELECT '================================================' AS '';
