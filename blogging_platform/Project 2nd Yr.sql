create database blog_db;
use blog_db;
create table users (
    user_id int unique key auto_increment,
    username varchar(50) primary key not null,
    Name varchar(50),
    Age int,
    Gender varchar(20),
    email varchar(100) unique not null,
    password varchar(255) not null,
    created_at Date
);
create table posts (
    post_id int primary key auto_increment,
    username varchar(50),
    title varchar(255) not null,
    content varchar(1000),
    created_at Date,
    foreign key (username) references users(username)
);
create table comments (
    comment_id int primary key auto_increment,
    post_id int,
    username varchar(50),
    content varchar(1000),
    created_at Date,
    foreign key (post_id) references posts(post_id),
    foreign key (username) references users(username)
);

create table likes (
    like_id int auto_increment PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    post_id int DEFAULT NULL,
    comment_id int DEFAULT NULL,
    created_at DATE,
    FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE,
    FOREIGN KEY (post_id) REFERENCES posts(post_id) ON DELETE CASCADE,
    FOREIGN KEY (comment_id) REFERENCES comments(comment_id) ON DELETE CASCADE
);

create table reports (
    report_id int auto_increment PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    post_id int DEFAULT NULL,
    comment_id int DEFAULT NULL,
    reason VARCHAR(255) NOT NULL,
    created_at DATE,
    FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE,
    FOREIGN KEY (post_id) REFERENCES posts(post_id) ON DELETE CASCADE,
    FOREIGN KEY (comment_id) REFERENCES comments(comment_id) ON DELETE CASCADE
);

INSERT intO users (username, Name, Age, Gender, email, password, created_at) VALUES
('john_doe', 'John Doe', 25, 'Male', 'john@example.com', 'hashed_password1', '2024-02-01'),
('jane_smith', 'Jane Smith', 28, 'Female', 'jane@example.com', 'hashed_password2', '2024-02-02'),
('alex_brown', 'Alex Brown', 30, 'Non-Binary', 'alex@example.com', 'hashed_password3', '2024-02-03'),
('mike_jordan', 'Mike Jordan', 22, 'Male', 'mike@example.com', 'hashed_password4', '2024-02-04'),
('sara_lee', 'Sara Lee', 27, 'Female', 'sara@example.com', 'hashed_password5', '2024-02-05');

INSERT intO posts (username, title, content, created_at) VALUES
('john_doe', 'My First Blog Post', 'This is my first blog post. Excited to share my thoughts!', '2024-02-06'),
('jane_smith', 'Travel Diaries', 'I recently visited Norway and it was an amazing experience!', '2024-02-07'),
('alex_brown', 'Tech Trends 2024', 'Let’s talk about the latest trends in AI and Machine Learning.', '2024-02-08'),
('mike_jordan', 'Fitness Tips', 'Here are 5 fitness tips that will change your life.', '2024-02-09'),
('sara_lee', 'Cooking with Love', 'Cooking is my passion. Here’s my favorite recipe!', '2024-02-10');

INSERT intO comments (post_id, username, content, created_at) VALUES
(1, 'jane_smith', 'Great post, John! Looking forward to more!', '2024-02-06'),
(2, 'alex_brown', 'Norway sounds amazing! Can you share some travel tips?', '2024-02-07'),
(3, 'mike_jordan', 'AI is evolving so fast. What do you think about ChatGPT-5?', '2024-02-08'),
(4, 'sara_lee', 'These fitness tips are great. Thanks for sharing!', '2024-02-09'),
(5, 'john_doe', 'I love cooking too! Can’t wait to try your recipe.', '2024-02-10');

INSERT intO likes (username, post_id, comment_id, created_at) VALUES
('jane_smith', 1, NULL, '2024-02-06'),
('alex_brown', 2, NULL, '2024-02-07'),
('mike_jordan', 3, NULL, '2024-02-08'),
('sara_lee', 4, NULL, '2024-02-09'),
('john_doe', NULL, 2, '2024-02-07');

INSERT intO reports (username, post_id, comment_id, reason, created_at) VALUES
('mike_jordan', 1, NULL, 'This post contains false information.', '2024-02-06'),
('sara_lee', 2, NULL, 'Inappropriate language in the post.', '2024-02-07'),
('john_doe', NULL, 3, 'Spam comment.', '2024-02-08'),
('jane_smith', NULL, 4, 'Harassment in comments.', '2024-02-09'),
('alex_brown', 5, NULL, 'Plagiarized content.', '2024-02-10');
