import os
import mysql.connector

DB_HOST = os.getenv("SNAPSHOTSPY_DB_HOST", "localhost")
DB_USER = os.getenv("SNAPSHOTSPY_DB_USER", "root")
DB_PASS = os.getenv("SNAPSHOTSPY_DB_PASS", "")
DB_NAME = os.getenv("SNAPSHOTSPY_DB_NAME", "videoeliha")


def _connect():
    return mysql.connector.connect(
        user=DB_USER,
        password=DB_PASS,
        host=DB_HOST,
        database=DB_NAME,
    )


def select(q):
    cnx = _connect()
    cur = cnx.cursor(dictionary=True)
    cur.execute(q)
    result = cur.fetchall()
    cur.close()
    cnx.close()
    return result


def update(q):
    cnx = _connect()
    cur = cnx.cursor(dictionary=True)
    cur.execute(q)
    cnx.commit()
    result = cur.rowcount
    cur.close()
    cnx.close()
    return result


def delete(q):
    cnx = _connect()
    cur = cnx.cursor(dictionary=True)
    cur.execute(q)
    cnx.commit()
    result = cur.rowcount
    cur.close()
    cnx.close()
    return result


def insert(q):
    cnx = _connect()
    cur = cnx.cursor(dictionary=True)
    cur.execute(q)
    cnx.commit()
    result = cur.lastrowid
    cur.close()
    cnx.close()
    return result
