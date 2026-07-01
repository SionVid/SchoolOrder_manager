CREATE DATABASE IF NOT EXISTS express_pickup DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE express_pickup;

CREATE TABLE IF NOT EXISTS users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    account VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(128) NOT NULL,
    name VARCHAR(50) NOT NULL,
    role ENUM('管理员','学生','代取员') NOT NULL DEFAULT '学生',
    sex VARCHAR(10) DEFAULT NULL,
    age INT DEFAULT NULL,
    tel VARCHAR(20) DEFAULT NULL,
    stu_no VARCHAR(30) DEFAULT NULL,
    qq VARCHAR(30) DEFAULT NULL,
    weixin VARCHAR(50) DEFAULT NULL,
    address VARCHAR(255) DEFAULT NULL,
    status TINYINT NOT NULL DEFAULT 1,
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS express_order (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    order_no VARCHAR(40) NOT NULL UNIQUE,
    student_id INT NOT NULL,
    courier_id INT DEFAULT NULL,
    pickup_address VARCHAR(255) NOT NULL,
    delivery_address VARCHAR(255) NOT NULL,
    express_company VARCHAR(50) NOT NULL,
    tracking_no VARCHAR(80) NOT NULL,
    package_desc VARCHAR(255) DEFAULT NULL,
    reward DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    status ENUM('待接单','已接单','取件中','已送达','已取消') NOT NULL DEFAULT '待接单',
    publish_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    accept_time DATETIME DEFAULT NULL,
    finish_time DATETIME DEFAULT NULL,
    remark VARCHAR(255) DEFAULT NULL,
    FOREIGN KEY (student_id) REFERENCES users(user_id),
    FOREIGN KEY (courier_id) REFERENCES users(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS order_log (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT NOT NULL,
    action VARCHAR(50) NOT NULL,
    operator_id INT NOT NULL,
    action_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    note VARCHAR(255) DEFAULT NULL,
    FOREIGN KEY (order_id) REFERENCES express_order(order_id),
    FOREIGN KEY (operator_id) REFERENCES users(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS system_notice (
    notice_id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(100) NOT NULL,
    content TEXT NOT NULL,
    publisher_id INT NOT NULL,
    publish_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (publisher_id) REFERENCES users(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT IGNORE INTO users(account, password, name, role, tel) VALUES
('admin', '123456', '系统管理员', '管理员', '13800000000'),
('student1', '123456', '张三', '学生', '13800000001'),
('courier1', '123456', '李四', '代取员', '13800000002');
