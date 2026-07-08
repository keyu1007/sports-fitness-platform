DROP DATABASE IF EXISTS sports_fitness_db;
CREATE DATABASE sports_fitness_db DEFAULT CHARSET=utf8;
USE sports_fitness_db;

-- 用户表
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
    created_at      DATETIME NOT NULL COMMENT '注册时间',
    updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                                                            COMMENT '最后更新时间',
    INDEX idx_users_username (username),
    INDEX idx_users_email (email),
    INDEX idx_users_role (role),
    INDEX idx_users_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='用户表';

-- 分类表
CREATE TABLE categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    sort INT DEFAULT 0,
    created_at DATETIME NOT NULL,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='内容分类';

-- 教学内容表
CREATE TABLE contents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    content_type VARCHAR(50) NOT NULL,
    content_text TEXT,
    cover_image VARCHAR(500),
    author VARCHAR(100),
    status ENUM('draft','published','offline') DEFAULT 'draft',
    published_at DATETIME NULL,
    favorite_count INT NOT NULL DEFAULT 0,
    like_count INT NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_cat(category_id),
    INDEX idx_status(status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='健身教学内容';

-- 点赞表
CREATE TABLE likes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    content_id INT NOT NULL,
    created_at DATETIME NOT NULL,
    UNIQUE uk_user_content(user_id, content_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='内容点赞记录';

-- 收藏表
CREATE TABLE favorites (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    content_id INT NOT NULL,
    created_at DATETIME NOT NULL,
    UNIQUE uk_user_content(user_id, content_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='内容收藏记录';

-- 问答帖子
CREATE TABLE questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    view_count INT DEFAULT 0,
    is_top TINYINT DEFAULT 0,
    status ENUM('normal','delete') DEFAULT 'normal',
    created_at DATETIME NOT NULL,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_uid(user_id),
    INDEX idx_status(status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='用户提问';

-- 问答回复
CREATE TABLE answers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    question_id INT NOT NULL,
    user_id INT NOT NULL,
    content TEXT NOT NULL,
    is_best TINYINT DEFAULT 0,
    created_at DATETIME NOT NULL,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_qid(question_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='问答回复';

-- 用户打卡记录表
CREATE TABLE checkins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    checkin_date DATE NOT NULL,
    exercise_type VARCHAR(100) NOT NULL,
    duration INT NOT NULL COMMENT '运动时长(分钟)',
    calories INT NOT NULL COMMENT '消耗卡路里',
    created_at DATETIME NOT NULL,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_uid(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='健身打卡';

-- 用户留言表
CREATE TABLE messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    content TEXT NOT NULL,
    audit_status ENUM('wait','pass','reject') DEFAULT 'wait',
    reply TEXT NULL,
    created_at DATETIME NOT NULL,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_audit(audit_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='用户留言反馈';

-- 操作日志表
CREATE TABLE logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    action VARCHAR(100) NOT NULL,
    target_type VARCHAR(50) NOT NULL,
    target_id INT NULL,
    detail TEXT,
    created_at DATETIME NOT NULL,
    INDEX idx_uid(user_id),
    INDEX idx_action(action)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COMMENT='后台操作日志';

-- 视图1 用户基础信息视图
CREATE VIEW v_user_profile AS
SELECT id,username,real_name,gender,age,role,status,avatar FROM users;

-- 视图2 内容统计视图
CREATE VIEW v_content_stats AS
SELECT c.id,c.title,c.favorite_count,c.like_count,cat.name category_name
FROM contents c LEFT JOIN categories cat ON c.category_id=cat.id;

-- 存储过程 sp_user_checkin_stats
DROP PROCEDURE IF EXISTS sp_user_checkin_stats;
DELIMITER //
CREATE PROCEDURE sp_user_checkin_stats(
    IN  p_user_id  INT,
    IN  p_year     INT,
    IN  p_month    INT
)
BEGIN
    DECLARE v_total_days     INT DEFAULT 0;
    DECLARE v_total_duration INT DEFAULT 0;
    DECLARE v_total_calories INT DEFAULT 0;
    DECLARE v_exercise_types VARCHAR(500) DEFAULT '';

    IF p_month IS NOT NULL THEN
        SELECT
            COUNT(DISTINCT checkin_date),
            COALESCE(SUM(duration), 0),
            COALESCE(SUM(calories), 0),
            COALESCE(GROUP_CONCAT(DISTINCT exercise_type ORDER BY exercise_type SEPARATOR '、'), '')
        INTO v_total_days, v_total_duration, v_total_calories, v_exercise_types
        FROM checkins
        WHERE user_id = p_user_id
          AND YEAR(checkin_date) = p_year
          AND MONTH(checkin_date) = p_month;
    ELSE
        SELECT
            COUNT(DISTINCT checkin_date),
            COALESCE(SUM(duration), 0),
            COALESCE(SUM(calories), 0),
            COALESCE(GROUP_CONCAT(DISTINCT exercise_type ORDER BY exercise_type SEPARATOR '、'), '')
        INTO v_total_days, v_total_duration, v_total_calories, v_exercise_types
        FROM checkins
        WHERE user_id = p_user_id;
    END IF;

    SELECT
        p_user_id AS user_id,
        p_year AS year,
        p_month AS month,
        v_total_days AS total_days,
        v_total_duration AS total_duration_minutes,
        v_total_calories AS total_calories,
        v_exercise_types AS exercise_types;
END //
DELIMITER ;