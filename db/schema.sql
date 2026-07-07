-- =============================================================================
-- 体育健身指导平台 - 完整建表脚本
-- =============================================================================
-- 适用数据库: MySQL 5.7+
-- 编码: utf8mb4
-- 执行方式: mysql -u root -p < db/schema.sql
--          或在 MySQL 命令行中执行: source db/schema.sql
-- =============================================================================

-- ---------------------------------------------------------------
-- 0. 创建数据库并选择
-- ---------------------------------------------------------------
DROP DATABASE IF EXISTS sports_fitness_db;
CREATE DATABASE sports_fitness_db
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;
USE sports_fitness_db;


-- =============================================================================
-- 第一部分：数据表定义（共10张）
-- =============================================================================

-- ---------------------------------------------------------------
-- 1. users 用户表
-- ---------------------------------------------------------------
-- 说明：存储平台所有用户（普通用户、教练、管理员）
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS users;
CREATE TABLE users (
    id              INT AUTO_INCREMENT PRIMARY KEY          COMMENT '用户ID（主键）',
    username        VARCHAR(50)  NOT NULL UNIQUE            COMMENT '用户名（登录账号）',
    password        VARCHAR(255) NOT NULL                   COMMENT '加密后的密码（哈希）',
    email           VARCHAR(100) DEFAULT NULL UNIQUE        COMMENT '电子邮箱',
    phone           VARCHAR(20)  DEFAULT NULL               COMMENT '手机号码',
    real_name       VARCHAR(50)  DEFAULT NULL               COMMENT '真实姓名',
    gender          ENUM('male','female','other') DEFAULT 'other' COMMENT '性别',
    age             TINYINT UNSIGNED DEFAULT NULL           COMMENT '年龄',
    height          DECIMAL(5,2) DEFAULT NULL               COMMENT '身高（cm）',
    weight          DECIMAL(5,2) DEFAULT NULL               COMMENT '体重（kg）',
    fitness_goal    VARCHAR(200) DEFAULT NULL               COMMENT '健身目标（如减脂、增肌、塑形）',
    role            ENUM('admin','coach','user') NOT NULL DEFAULT 'user'
                                                            COMMENT '角色：admin=管理员, coach=教练, user=普通用户',
    status          ENUM('active','frozen') NOT NULL DEFAULT 'active'
                                                            COMMENT '账户状态：active=正常, frozen=冻结',
    avatar          VARCHAR(500) DEFAULT NULL               COMMENT '头像图片URL',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
    updated_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                                                            COMMENT '最后更新时间',
    INDEX idx_users_username (username),
    INDEX idx_users_email (email),
    INDEX idx_users_role (role),
    INDEX idx_users_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';


-- ---------------------------------------------------------------
-- 2. categories 健身分类表
-- ---------------------------------------------------------------
-- 说明：健身内容的分类导航（如球类、力量训练、有氧运动、康复训练）
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS categories;
CREATE TABLE categories (
    id              INT AUTO_INCREMENT PRIMARY KEY          COMMENT '分类ID（主键）',
    name            VARCHAR(50)  NOT NULL UNIQUE            COMMENT '分类名称（如"球类运动"）',
    description     VARCHAR(500) DEFAULT NULL               COMMENT '分类简介',
    sort_order      INT NOT NULL DEFAULT 0                  COMMENT '排序权重（数字越大越靠前）',
    status          ENUM('active','disabled') NOT NULL DEFAULT 'active'
                                                            COMMENT '状态：active=启用, disabled=禁用',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_categories_sort (sort_order),
    INDEX idx_categories_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='健身分类表';


-- ---------------------------------------------------------------
-- 3. contents 教学内容表
-- ---------------------------------------------------------------
-- 说明：健身教学内容（文章、视频、图集等）
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS contents;
CREATE TABLE contents (
    id              INT AUTO_INCREMENT PRIMARY KEY          COMMENT '教学内容ID（主键）',
    category_id     INT NOT NULL                            COMMENT '所属分类ID（外键 → categories.id）',
    title           VARCHAR(200) NOT NULL                   COMMENT '内容标题',
    content_type    ENUM('article','video','image','audio') NOT NULL DEFAULT 'article'
                                                            COMMENT '内容类型：article=文章, video=视频, image=图集, audio=音频',
    cover_image     VARCHAR(500) DEFAULT NULL               COMMENT '封面图片URL',
    video_url       VARCHAR(500) DEFAULT NULL               COMMENT '视频链接URL',
    content_text    LONGTEXT DEFAULT NULL                   COMMENT '正文内容（富文本HTML）',
    description     VARCHAR(500) DEFAULT NULL               COMMENT '内容摘要',
    author          VARCHAR(50)  DEFAULT NULL               COMMENT '作者/发布者',
    view_count      INT NOT NULL DEFAULT 0                  COMMENT '浏览次数',
    favorite_count  INT NOT NULL DEFAULT 0                  COMMENT '收藏次数（由触发器自动维护）',
    like_count      INT NOT NULL DEFAULT 0                  COMMENT '点赞次数（由触发器自动维护）',
    status          ENUM('draft','published','archived') NOT NULL DEFAULT 'draft'
                                                            COMMENT '状态：draft=草稿, published=已发布, archived=已下架',
    published_at    DATETIME DEFAULT NULL                   COMMENT '发布时间',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                                                            COMMENT '最后更新时间',
    INDEX idx_contents_category (category_id),
    INDEX idx_contents_type (content_type),
    INDEX idx_contents_status (status),
    INDEX idx_contents_title (title),
    INDEX idx_contents_category_status (category_id, status),
    -- 全文索引：用于标题模糊搜索（MySQL 5.7+ 支持 InnoDB 全文索引）
    FULLTEXT INDEX ft_contents_title (title) WITH PARSER ngram,
    CONSTRAINT fk_contents_category
        FOREIGN KEY (category_id) REFERENCES categories(id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='教学内容表';


-- ---------------------------------------------------------------
-- 4. favorites 收藏表
-- ---------------------------------------------------------------
-- 说明：用户收藏教学内容的关系表
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS favorites;
CREATE TABLE favorites (
    id              INT AUTO_INCREMENT PRIMARY KEY          COMMENT '收藏记录ID（主键）',
    user_id         INT NOT NULL                            COMMENT '用户ID（外键 → users.id）',
    content_id      INT NOT NULL                            COMMENT '教学内容ID（外键 → contents.id）',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '收藏时间',
    UNIQUE INDEX uk_user_content (user_id, content_id),     -- 同一用户对同一内容只能收藏一次
    INDEX idx_favorites_user (user_id),
    INDEX idx_favorites_content (content_id),
    CONSTRAINT fk_favorites_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_favorites_content
        FOREIGN KEY (content_id) REFERENCES contents(id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='收藏表';


-- ---------------------------------------------------------------
-- 5. likes 点赞表
-- ---------------------------------------------------------------
-- 说明：用户对教学内容的点赞关系表
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS likes;
CREATE TABLE likes (
    id              INT AUTO_INCREMENT PRIMARY KEY          COMMENT '点赞记录ID（主键）',
    user_id         INT NOT NULL                            COMMENT '用户ID（外键 → users.id）',
    content_id      INT NOT NULL                            COMMENT '教学内容ID（外键 → contents.id）',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '点赞时间',
    UNIQUE INDEX uk_like_user_content (user_id, content_id),-- 同一用户对同一内容只能点赞一次
    INDEX idx_likes_user (user_id),
    INDEX idx_likes_content (content_id),
    CONSTRAINT fk_likes_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_likes_content
        FOREIGN KEY (content_id) REFERENCES contents(id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='点赞表';


-- ---------------------------------------------------------------
-- 6. questions 问答表
-- ---------------------------------------------------------------
-- 说明：用户提问的问答帖子
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS questions;
CREATE TABLE questions (
    id              INT AUTO_INCREMENT PRIMARY KEY          COMMENT '问答ID（主键）',
    user_id         INT NOT NULL                            COMMENT '提问用户ID（外键 → users.id）',
    title           VARCHAR(200) NOT NULL                   COMMENT '问题标题',
    content         TEXT NOT NULL                           COMMENT '问题详细描述',
    category_id     INT DEFAULT NULL                        COMMENT '所属分类ID（外键 → categories.id，可为空）',
    view_count      INT NOT NULL DEFAULT 0                  COMMENT '浏览次数',
    answer_count    INT NOT NULL DEFAULT 0                  COMMENT '回复数量',
    is_top          TINYINT(1) NOT NULL DEFAULT 0           COMMENT '是否置顶：0=否, 1=是',
    status          ENUM('normal','deleted') NOT NULL DEFAULT 'normal'
                                                            COMMENT '状态：normal=正常, deleted=已删除',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '提问时间',
    updated_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                                                            COMMENT '最后更新时间',
    INDEX idx_questions_user (user_id),
    INDEX idx_questions_category (category_id),
    INDEX idx_questions_status (status),
    INDEX idx_questions_is_top (is_top),
    INDEX idx_questions_created (created_at),
    CONSTRAINT fk_questions_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_questions_category
        FOREIGN KEY (category_id) REFERENCES categories(id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='问答表';


-- ---------------------------------------------------------------
-- 7. answers 问答回复表
-- ---------------------------------------------------------------
-- 说明：用户对问题的回复（答案）
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS answers;
CREATE TABLE answers (
    id              INT AUTO_INCREMENT PRIMARY KEY          COMMENT '回复ID（主键）',
    question_id     INT NOT NULL                            COMMENT '所属问题ID（外键 → questions.id）',
    user_id         INT NOT NULL                            COMMENT '回复用户ID（外键 → users.id）',
    content         TEXT NOT NULL                           COMMENT '回复内容',
    is_best         TINYINT(1) NOT NULL DEFAULT 0           COMMENT '是否最佳答案：0=否, 1=是',
    status          ENUM('normal','deleted') NOT NULL DEFAULT 'normal'
                                                            COMMENT '状态：normal=正常, deleted=已删除',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '回复时间',
    INDEX idx_answers_question (question_id),
    INDEX idx_answers_user (user_id),
    INDEX idx_answers_is_best (is_best),
    INDEX idx_answers_created (created_at),
    CONSTRAINT fk_answers_question
        FOREIGN KEY (question_id) REFERENCES questions(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_answers_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='问答回复表';


-- ---------------------------------------------------------------
-- 8. checkins 运动打卡表
-- ---------------------------------------------------------------
-- 说明：用户每日运动打卡记录
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS checkins;
CREATE TABLE checkins (
    id              INT AUTO_INCREMENT PRIMARY KEY          COMMENT '打卡记录ID（主键）',
    user_id         INT NOT NULL                            COMMENT '用户ID（外键 → users.id）',
    checkin_date    DATE NOT NULL                           COMMENT '打卡日期',
    exercise_type   VARCHAR(100) DEFAULT NULL               COMMENT '运动类型（如跑步、游泳、力量训练）',
    duration        INT UNSIGNED DEFAULT NULL               COMMENT '运动时长（分钟）',
    calories        INT UNSIGNED DEFAULT NULL               COMMENT '消耗卡路里（千卡）',
    note            VARCHAR(500) DEFAULT NULL               COMMENT '打卡备注',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '打卡时间',
    INDEX idx_checkins_user_date (user_id, checkin_date),   -- 联合索引：用于按用户+日期查询
    INDEX idx_checkins_date (checkin_date),
    INDEX idx_checkins_exercise (exercise_type),
    CONSTRAINT fk_checkins_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='运动打卡表';


-- ---------------------------------------------------------------
-- 9. messages 留言表
-- ---------------------------------------------------------------
-- 说明：前台用户留言及管理员回复
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS messages;
CREATE TABLE messages (
    id              INT AUTO_INCREMENT PRIMARY KEY          COMMENT '留言ID（主键）',
    user_id         INT NOT NULL                            COMMENT '留言用户ID（外键 → users.id）',
    content         TEXT NOT NULL                           COMMENT '留言内容',
    status          ENUM('pending','approved','rejected') NOT NULL DEFAULT 'pending'
                                                            COMMENT '审核状态：pending=待审核, approved=已通过, rejected=已驳回',
    reply_content   TEXT DEFAULT NULL                       COMMENT '管理员回复内容',
    replied_at      DATETIME DEFAULT NULL                   COMMENT '管理员回复时间',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '留言时间',
    INDEX idx_messages_user (user_id),
    INDEX idx_messages_status (status),
    INDEX idx_messages_created (created_at),
    CONSTRAINT fk_messages_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='留言表';


-- ---------------------------------------------------------------
-- 10. logs 操作日志表
-- ---------------------------------------------------------------
-- 说明：记录管理员的所有重要操作，用于审计追溯
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS logs;
CREATE TABLE logs (
    id              INT AUTO_INCREMENT PRIMARY KEY          COMMENT '日志ID（主键）',
    user_id         INT NOT NULL                            COMMENT '操作人ID（外键 → users.id）',
    action          VARCHAR(100) NOT NULL                   COMMENT '操作类型（如"发布内容""删除问答""冻结用户"）',
    target_type     VARCHAR(50) NOT NULL                    COMMENT '目标类型（如"content""user""question""message"）',
    target_id       INT DEFAULT NULL                        COMMENT '目标记录ID',
    detail          VARCHAR(1000) DEFAULT NULL              COMMENT '操作详情',
    ip_address      VARCHAR(45) DEFAULT NULL                COMMENT '操作人IP地址（支持IPv6）',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    INDEX idx_logs_user (user_id),
    INDEX idx_logs_action (action),
    INDEX idx_logs_target (target_type, target_id),
    INDEX idx_logs_created (created_at),
    CONSTRAINT fk_logs_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='操作日志表';


-- =============================================================================
-- 第二部分：视图
-- =============================================================================

-- ---------------------------------------------------------------
-- 视图1: v_user_profile - 用户综合信息视图
-- ---------------------------------------------------------------
-- 说明：汇总用户基本信息 + 打卡数 + 收藏数 + 提问数，用于个人中心展示
-- ---------------------------------------------------------------
DROP VIEW IF EXISTS v_user_profile;
CREATE VIEW v_user_profile AS
SELECT
    u.id,
    u.username,
    u.email,
    u.phone,
    u.real_name,
    u.gender,
    u.age,
    u.height,
    u.weight,
    u.fitness_goal,
    u.role,
    u.status,
    u.avatar,
    u.created_at,
    u.updated_at,
    -- 统计打卡次数
    COALESCE(
        (SELECT COUNT(*) FROM checkins c WHERE c.user_id = u.id), 0
    ) AS checkin_count,
    -- 统计收藏数量
    COALESCE(
        (SELECT COUNT(*) FROM favorites f WHERE f.user_id = u.id), 0
    ) AS favorite_count,
    -- 统计提问数量
    COALESCE(
        (SELECT COUNT(*) FROM questions q WHERE q.user_id = u.id AND q.status = 'normal'), 0
    ) AS question_count
FROM
    users u;


-- ---------------------------------------------------------------
-- 视图2: v_content_stats - 教学内容统计视图
-- ---------------------------------------------------------------
-- 说明：统计每篇内容的实际收藏数和点赞数（与触发器维护的冗余字段对照）
-- ---------------------------------------------------------------
DROP VIEW IF EXISTS v_content_stats;
CREATE VIEW v_content_stats AS
SELECT
    ct.id,
    ct.title,
    ct.content_type,
    ct.category_id,
    cat.name AS category_name,
    ct.status,
    ct.view_count,
    -- 实际收藏数
    COALESCE(
        (SELECT COUNT(*) FROM favorites f WHERE f.content_id = ct.id), 0
    ) AS actual_favorite_count,
    -- 实际点赞数
    COALESCE(
        (SELECT COUNT(*) FROM likes lk WHERE lk.content_id = ct.id), 0
    ) AS actual_like_count,
    -- 触发器维护的冗余字段（用于对比检查数据一致性）
    ct.favorite_count AS stored_favorite_count,
    ct.like_count     AS stored_like_count,
    ct.published_at,
    ct.created_at
FROM
    contents ct
    LEFT JOIN categories cat ON ct.category_id = cat.id;


-- =============================================================================
-- 第三部分：存储过程
-- =============================================================================

-- ---------------------------------------------------------------
-- 存储过程: sp_user_checkin_stats
-- ---------------------------------------------------------------
-- 说明：按年/月统计指定用户的打卡数据
-- 参数：
--   p_user_id (INT):    用户ID
--   p_year    (INT):    统计年份（如 2025）
--   p_month   (INT):    统计月份（1-12，传 NULL 则统计全年）
-- 返回：
--   打卡天数、总运动时长（分钟）、总消耗卡路里、运动类型列表
-- ---------------------------------------------------------------
DROP PROCEDURE IF EXISTS sp_user_checkin_stats;

DELIMITER //

CREATE PROCEDURE sp_user_checkin_stats(
    IN  p_user_id  INT,
    IN  p_year     INT,
    IN  p_month    INT
)
BEGIN
    -- 声明变量
    DECLARE v_total_days     INT DEFAULT 0;
    DECLARE v_total_duration INT DEFAULT 0;
    DECLARE v_total_calories INT DEFAULT 0;
    DECLARE v_exercise_types VARCHAR(500) DEFAULT '';

    -- 按条件统计打卡数据
    IF p_month IS NOT NULL THEN
        -- 统计指定月份
        SELECT
            COUNT(DISTINCT checkin_date),
            COALESCE(SUM(duration), 0),
            COALESCE(SUM(calories), 0),
            COALESCE(GROUP_CONCAT(DISTINCT exercise_type ORDER BY exercise_type SEPARATOR '、'), '')
        INTO
            v_total_days,
            v_total_duration,
            v_total_calories,
            v_exercise_types
        FROM checkins
        WHERE user_id = p_user_id
          AND YEAR(checkin_date) = p_year
          AND MONTH(checkin_date) = p_month;
    ELSE
        -- 统计全年
        SELECT
            COUNT(DISTINCT checkin_date),
            COALESCE(SUM(duration), 0),
            COALESCE(SUM(calories), 0),
            COALESCE(GROUP_CONCAT(DISTINCT exercise_type ORDER BY exercise_type SEPARATOR '、'), '')
        INTO
            v_total_days,
            v_total_duration,
            v_total_calories,
            v_exercise_types
        FROM checkins
        WHERE user_id = p_user_id
          AND YEAR(checkin_date) = p_year;
    END IF;

    -- 返回结果集
    SELECT
        p_user_id               AS user_id,
        p_year                  AS year,
        p_month                 AS month,
        v_total_days            AS total_days,
        v_total_duration        AS total_duration_minutes,
        v_total_calories        AS total_calories,
        v_exercise_types        AS exercise_types;

END //

DELIMITER ;


-- =============================================================================
-- 第四部分：触发器（自动维护计数冗余字段）
-- =============================================================================

-- ---------------------------------------------------------------
-- 触发器1: tr_favorites_insert - 新增收藏时自动增加 contents.favorite_count
-- ---------------------------------------------------------------
DROP TRIGGER IF EXISTS tr_favorites_insert;

DELIMITER //

CREATE TRIGGER tr_favorites_insert
    AFTER INSERT ON favorites
    FOR EACH ROW
BEGIN
    UPDATE contents
    SET favorite_count = favorite_count + 1
    WHERE id = NEW.content_id;
END //

DELIMITER ;


-- ---------------------------------------------------------------
-- 触发器2: tr_favorites_delete - 删除收藏时自动减少 contents.favorite_count
-- ---------------------------------------------------------------
DROP TRIGGER IF EXISTS tr_favorites_delete;

DELIMITER //

CREATE TRIGGER tr_favorites_delete
    AFTER DELETE ON favorites
    FOR EACH ROW
BEGIN
    UPDATE contents
    SET favorite_count = GREATEST(favorite_count - 1, 0)
    WHERE id = OLD.content_id;
END //

DELIMITER ;


-- ---------------------------------------------------------------
-- 触发器3: tr_likes_insert - 新增点赞时自动增加 contents.like_count
-- ---------------------------------------------------------------
DROP TRIGGER IF EXISTS tr_likes_insert;

DELIMITER //

CREATE TRIGGER tr_likes_insert
    AFTER INSERT ON likes
    FOR EACH ROW
BEGIN
    UPDATE contents
    SET like_count = like_count + 1
    WHERE id = NEW.content_id;
END //

DELIMITER ;


-- ---------------------------------------------------------------
-- 触发器4: tr_likes_delete - 取消点赞时自动减少 contents.like_count
-- ---------------------------------------------------------------
DROP TRIGGER IF EXISTS tr_likes_delete;

DELIMITER //

CREATE TRIGGER tr_likes_delete
    AFTER DELETE ON likes
    FOR EACH ROW
BEGIN
    UPDATE contents
    SET like_count = GREATEST(like_count - 1, 0)
    WHERE id = OLD.content_id;
END //

DELIMITER ;


-- =============================================================================
-- 第五部分：事务示例（MySQL语法展示，实际在Python中实现）
-- =============================================================================
-- 说明：以下是"内容发布 + 操作日志同步提交"的 SQL 事务模板。
-- 实际代码中用 Python 的 get_db() + commit()/rollback() 实现，
-- 此处展示 MySQL 语法供参考和数据库测试使用。
-- =============================================================================

-- 示例（可手动执行测试）：
/*
START TRANSACTION;

-- 步骤1: 发布内容（将草稿改为已发布）
UPDATE contents
SET status = 'published', published_at = NOW()
WHERE id = 1 AND status = 'draft';

-- 步骤2: 同步写入操作日志
INSERT INTO logs (user_id, action, target_type, target_id, detail, ip_address, created_at)
VALUES (1, '发布内容', 'content', 1, '发布了教学内容《哑铃卧推教程》', '127.0.0.1', NOW());

-- 如果以上两步都成功则提交，否则回滚
COMMIT;
-- ROLLBACK;  -- 如需回滚则执行此句
*/


-- =============================================================================
-- 第六部分：索引补充（已在建表语句中包含，此处列出说明）
-- =============================================================================
-- 以下是重要的索引设计说明：

-- 1. contents.title 全文索引（支持中文分词搜索）
--    已在建表语句中创建：
--    FULLTEXT INDEX ft_contents_title (title) WITH PARSER ngram

-- 2. checkins(user_id, checkin_date) 联合索引
--    已在建表语句中创建：
--    INDEX idx_checkins_user_date (user_id, checkin_date)

-- 3. contents(category_id, status) 联合索引
--    已在建表语句中创建：
--    INDEX idx_contents_category_status (category_id, status)


-- =============================================================================
-- 第七部分：权限管理脚本
-- =============================================================================
-- 说明：创建数据库角色并分配权限（MySQL 5.7 使用用户模拟角色）
-- 实际部署时，根据环境修改密码。

-- 创建三个数据库用户（模拟角色）
-- 注意：MySQL 5.7 没有原生 ROLE，用独立用户 + GRANT 实现权限控制
-- MySQL 8.0+ 支持 CREATE ROLE

-- 1. 管理员用户：拥有全部权限
DROP USER IF EXISTS 'fitness_admin'@'localhost';
CREATE USER 'fitness_admin'@'localhost' IDENTIFIED BY 'Admin@123456';
GRANT ALL PRIVILEGES ON sports_fitness_db.* TO 'fitness_admin'@'localhost';

-- 2. 教练用户：可读写内容/问答，但不可管理用户
DROP USER IF EXISTS 'fitness_coach'@'localhost';
CREATE USER 'fitness_coach'@'localhost' IDENTIFIED BY 'Coach@123456';
GRANT SELECT, INSERT, UPDATE, DELETE ON sports_fitness_db.contents   TO 'fitness_coach'@'localhost';
GRANT SELECT, INSERT, UPDATE, DELETE ON sports_fitness_db.questions  TO 'fitness_coach'@'localhost';
GRANT SELECT, INSERT, UPDATE, DELETE ON sports_fitness_db.answers    TO 'fitness_coach'@'localhost';
GRANT SELECT ON sports_fitness_db.categories                         TO 'fitness_coach'@'localhost';
GRANT SELECT ON sports_fitness_db.users                              TO 'fitness_coach'@'localhost';
GRANT SELECT, UPDATE ON sports_fitness_db.messages                   TO 'fitness_coach'@'localhost';
GRANT EXECUTE ON PROCEDURE sports_fitness_db.sp_user_checkin_stats   TO 'fitness_coach'@'localhost';

-- 3. 普通用户（应用程序连接用）：基本读写权限
DROP USER IF EXISTS 'fitness_app'@'localhost';
CREATE USER 'fitness_app'@'localhost' IDENTIFIED BY 'App@123456';
GRANT SELECT, INSERT, UPDATE, DELETE ON sports_fitness_db.users      TO 'fitness_app'@'localhost';
GRANT SELECT ON sports_fitness_db.categories                         TO 'fitness_app'@'localhost';
GRANT SELECT ON sports_fitness_db.contents                           TO 'fitness_app'@'localhost';
GRANT SELECT, INSERT, DELETE ON sports_fitness_db.favorites          TO 'fitness_app'@'localhost';
GRANT SELECT, INSERT, DELETE ON sports_fitness_db.likes              TO 'fitness_app'@'localhost';
GRANT SELECT, INSERT, UPDATE ON sports_fitness_db.questions          TO 'fitness_app'@'localhost';
GRANT SELECT, INSERT, UPDATE ON sports_fitness_db.answers            TO 'fitness_app'@'localhost';
GRANT SELECT, INSERT ON sports_fitness_db.checkins                   TO 'fitness_app'@'localhost';
GRANT SELECT, INSERT ON sports_fitness_db.messages                   TO 'fitness_app'@'localhost';
GRANT SELECT ON sports_fitness_db.logs                               TO 'fitness_app'@'localhost';
GRANT EXECUTE ON PROCEDURE sports_fitness_db.sp_user_checkin_stats   TO 'fitness_app'@'localhost';

-- 刷新权限
FLUSH PRIVILEGES;


-- ---------------------------------------------------------------
-- 11. plans 健身计划表
-- ---------------------------------------------------------------
DROP TABLE IF EXISTS plans;
CREATE TABLE plans (
    id              INT AUTO_INCREMENT PRIMARY KEY          COMMENT '计划ID',
    user_id         INT NOT NULL                            COMMENT '用户ID',
    plan_name       VARCHAR(100) NOT NULL                   COMMENT '计划名称',
    exercise_type   VARCHAR(50)  DEFAULT NULL               COMMENT '运动类型',
    target_days     VARCHAR(50)  DEFAULT NULL               COMMENT '目标天数',
    duration        INT DEFAULT NULL                        COMMENT '单次时长(分钟)',
    note            TEXT DEFAULT NULL                       COMMENT '备注',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_plans_user (user_id),
    CONSTRAINT fk_plans_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='健身计划表';


-- =============================================================================
-- 执行完毕
-- =============================================================================
SELECT '================================================' AS '';
SELECT '  体育健身指导平台 - 数据库初始化完成！' AS message;
SELECT '  数据库：sports_fitness_db' AS '';
SELECT '  表数量：11 张' AS '';
SELECT '  视图数量：2 个（v_user_profile, v_content_stats）' AS '';
SELECT '  存储过程：1 个（sp_user_checkin_stats）' AS '';
SELECT '  触发器数量：4 个（收藏+/-，点赞+/-）' AS '';
SELECT '  用户数量：3 个（fitness_admin, fitness_coach, fitness_app）' AS '';
SELECT '================================================' AS '';
