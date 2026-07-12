CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    password VARCHAR(50) NOT NULL
);

INSERT INTO users (name, password) VALUES ('test', '1234');
INSERT INTO users (name, password) VALUES ('admin', '1111');

CREATE TABLE posts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(30) NOT NULL,
    content VARCHAR(100),
    writer VARCHAR(20) NOT NULL
);

INSERT INTO posts (title, content, writer) VALUES ('upload test', 'upload testing upload testing', 'admin');
INSERT INTO posts (title, content, writer) VALUES ('Hello', 'Hello? is it working?', 'test');