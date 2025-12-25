import mysql.connector as sql
from config import db_config


def user_exist(cid):
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    query = "SELECT username FROM users WHERE cid =%s;"
    cur.execute(query, (cid,))
    exists = cur.fetchone() is not None
    cur.close()
    conn.close()
    return exists


def rating_exist(cid, gid):
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    cur.execute(
        "SELECT 1 FROM ratings WHERE user_id=%s AND game_id=%s",
        (cid, gid)
    )
    exists = cur.fetchone() is not None
    cur.close()
    conn.close()
    return exists


def get_user_rating(cid, game_id):
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    cur.execute(
        "SELECT rating FROM ratings WHERE user_id=%s AND game_id=%s",
        (cid, game_id)
    )
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row[0] if row else None


def user_games_exist(cid, gid):
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    query = "SELECT status FROM user_games WHERE user_id =%s AND game_id=%s;"
    cur.execute(query, (cid, gid))
    status = cur.fetchone() is not None
    cur.close()
    conn.close()
    return status


def get_user_games_by_status(cid, status):
    conn = sql.connect(**db_config)
    cur = conn.cursor(dictionary=True)
    query = """
        SELECT game_id
        FROM user_games
        WHERE user_id = %s AND status = %s
    """
    cur.execute(query, (cid, status))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def get_game_avg_rating(game_id):
    conn = sql.connect(**db_config)
    cur = conn.cursor()
    query = """
        SELECT AVG(rating)
        FROM ratings
        WHERE game_id = %s
    """
    cur.execute(query, (game_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row[0] is None:
        return None
    return round(float(row[0]), 2)
