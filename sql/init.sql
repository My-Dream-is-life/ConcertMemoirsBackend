-- 在 MySQL 中执行本文件：mysql -u root -p < sql/init.sql
-- 创建数据库（表由应用启动时自动创建，也可以直接执行下面的建表语句）
CREATE DATABASE IF NOT EXISTS concert_memoirs
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE concert_memoirs;

CREATE TABLE IF NOT EXISTS users (
  id INT NOT NULL AUTO_INCREMENT COMMENT '用户 ID',
  user_name VARCHAR(50) NOT NULL COMMENT '用户名',
  password VARCHAR(255) NOT NULL COMMENT '加密后的密码哈希',
  is_active TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否启用',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (id),
  UNIQUE KEY ix_users_user_name (user_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';
