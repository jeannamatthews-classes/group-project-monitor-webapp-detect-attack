from flask import request
import psycopg2
import hashlib
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def create_user(username: str, password: str, db: psycopg2.connection):
    cur = db.cursor()
    try:
        cur.execute("INSERT INTO users (username, password) VALUES (%s,%s)",(username,password))
        rc = True
    except psycopg2.errors.UniqueViolation:
        rc = False
    db.commit()
    cur.close()
    return rc

def check_auth(username: str, password: str, db: psycopg2.connection, secure: bool) -> bool:
    # check if a username+password combination is valid
    cur = db.cursor()
    cur.execute("SELECT password FROM users WHERE username = %s",(username,))
    real_passwd = cur.fetchone()
    cur.close()

    if real_passwd is None:
        logger.warning("Authentication failed")
        return False

    real_passwd = real_passwd[0]

    # secure password hash check
    if secure:
        try:
            expire = int(password.split(":")[1])
        except (IndexError,AttributeError):
            # bad format
            logger.warning("Authentication failed")
            return False
        pre_digest: str = real_passwd + ":" + str(expire)
        real_digest: str = hashlib.sha256(pre_digest.encode('utf-8')).hexdigest()
        user_digest: str = password.split(":")[0]
        #  https://stackoverflow.com/a/75417916
        unix_timestamp = int((datetime.utcnow() - datetime(1970, 1, 1)).total_seconds())

        if expire < unix_timestamp:
            # expired
            logger.warning("Authentication failed")
            return False

        if real_digest == user_digest:
            logger.info("Authentication succeeded")
            return True
        else:
            logger.warning("Authentication failed")
            return False
    else:
        if password == real_passwd:
            logger.info("Authentication succeeded")
            return True
        else:
            logger.warning("Authentication failed")
            return False

def make_valid_cookie(password: str):
    # hashed (unsalted) password and return a valid cookie 

    expire = int((datetime.utcnow() - datetime(1970, 1, 1)).total_seconds()) + 300

    pre_digest: str = password + ":" + str(expire)
    real_digest: str = hashlib.sha256(pre_digest.encode('utf-8')).hexdigest()

    cookie = real_digest + ":" + str(expire)
    return cookie

def validate_user_cookie(r: request, db: psycopg2.connection, secure: bool):
    # return username based on cookie, and only if it is a valid login
    # if invalid or no user cookie, return none
    user = r.cookies.get("username")
    paswd = r.cookies.get("password")
    if check_auth(user,paswd,db, secure):
        return user
    else:
        return None