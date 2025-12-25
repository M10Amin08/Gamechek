import mysql.connector as sql
from config import db_config
dbname = db_config['database']


def create_db():
    conn = sql.connect(
        user=db_config["user"], password=db_config["password"], host=db_config["host"])
    cur = conn.cursor()
    cur.execute(f'create database if not exists {dbname};')
    conn.commit()
    cur.close()
    conn.close()


def create_table_users():
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            `cid` BIGINT UNSIGNED NOT NULL PRIMARY KEY,
            `username` VARCHAR(32) NOT NULL,
            `REGISTER_DATE`     DATETIME DEFAULT CURRENT_TIMESTAMP,
            `LAST_UPDATE`       TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    cur.close()
    conn.close()


def create_table_user_games():
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_games (
            `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
            `user_id` BIGINT UNSIGNED NOT NULL,
            `game_id` BIGINT NOT NULL,
            `status` ENUM('playing','finished') NOT NULL DEFAULT 'playing',
            `REGISTER_DATE`     DATETIME DEFAULT CURRENT_TIMESTAMP,
            `LAST_UPDATE`       TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            UNIQUE KEY ux_user_game (user_id, game_id),
            FOREIGN KEY (user_id) REFERENCES users(cid)
        );
    """)
    conn.commit()
    cur.close()
    conn.close()


def create_table_ratings():
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS ratings (
            `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
            `user_id`   BIGINT UNSIGNED NOT NULL,
            `game_id`   BIGINT NOT NULL,
            `rating`    TINYINT UNSIGNED NOT NULL,
            `REGISTER_DATE`     DATETIME DEFAULT CURRENT_TIMESTAMP,
            `LAST_UPDATE`       TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            UNIQUE KEY user_game_rating (user_id, game_id),
            FOREIGN KEY (user_id) REFERENCES users(cid)
        );
    """)
    conn.commit()
    cur.close()
    conn.close()


create_db()
create_table_users()
create_table_user_games()
create_table_ratings()
