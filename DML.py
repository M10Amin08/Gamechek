import mysql.connector as sql
from config import db_config


def insert_table_users(cid, username):
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    query = "INSERT IGNORE INTO users (cid, username) VALUES(%s,%s);"
    cur.execute(query, (cid, username))
    conn.commit()
    cur.close()
    conn.close()


def update_user(username, cid):
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    query = "UPDATE users SET username=%s WHERE cid=%s;"
    cur.execute(query, (username, cid))
    conn.commit()
    cur.close()
    conn.close()


def insert_table_user_games(user_id, game_id, status):
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    query = "INSERT INTO user_games (user_id,game_id,status) VALUES(%s,%s,%s);"
    cur.execute(query, (user_id, game_id, status))
    conn.commit()
    cur.close()
    conn.close()


def update_user_games(status, cid, gid):
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    query = "UPDATE user_games SET status=%s WHERE user_id =%s AND game_id=%s;"
    cur.execute(query, (status, cid, gid))
    conn.commit()
    cur.close()
    conn.close()


def insert_table_ratings(user_id, game_id, rating):
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    query = "INSERT INTO ratings (user_id,game_id,rating) VALUES(%s,%s,%s);"
    cur.execute(query, (user_id, game_id, rating))
    conn.commit()
    cur.close()
    conn.close()


def update_table_ratings(rating, cid, gid):
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    query = "UPDATE ratings SET rating=%s WHERE user_id =%s AND game_id=%s;"
    cur.execute(query, (rating, cid, gid))
    conn.commit()
    cur.close()
    conn.close()
