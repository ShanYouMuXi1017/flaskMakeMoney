-- 创建数据库
CREATE DATABASE IF NOT EXISTS flask_vue_demo CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS flask_server_data CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 使用数据库
USE flask_vue_demo;

-- 如果需要创建专用用户，取消注释以下行
-- CREATE USER IF NOT EXISTS 'flask_user'@'localhost' IDENTIFIED BY 'flask_password';
-- GRANT ALL PRIVILEGES ON flask_vue_demo.* TO 'flask_user'@'localhost';
-- GRANT ALL PRIVILEGES ON flask_server_data.* TO 'flask_user'@'localhost';
-- FLUSH PRIVILEGES;

-- 显示数据库
SHOW DATABASES;
