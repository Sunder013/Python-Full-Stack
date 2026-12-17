-- Run inside an empty MySQL database.
CREATE TABLE user (
 userid INT AUTO_INCREMENT PRIMARY KEY, usename VARCHAR(255), useremail VARCHAR(254) NOT NULL UNIQUE,
 userpassword VARCHAR(255) NOT NULL, useraddress TEXT, otp VARCHAR(16), otp_expiry_time DATETIME, account_status VARCHAR(16)
);
CREATE TABLE notes (
 notesid INT AUTO_INCREMENT PRIMARY KEY, title VARCHAR(255), description TEXT,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, added_by INT NOT NULL REFERENCES user(userid)
);
CREATE TABLE files (
 filesid INT AUTO_INCREMENT PRIMARY KEY, filename VARCHAR(255), filedata LONGBLOB,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, added_by INT NOT NULL REFERENCES user(userid)
);
