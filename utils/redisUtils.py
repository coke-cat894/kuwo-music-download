# -*- coding: utf-8 -*-
"""
@Time ： 2023/3/21 10:35
@Auth ： maqing
@File ：redisUtils.py
@IDE ：PyCharm
@Motto：ABC(Always Be Coding)
"""
import time

# 连接池
# 把他做成单例，写在一个文件里面，import它
import redis

from utils.CONSTANT import ONLINE
from utils.logConfig import log as logging

class RedisConfig:
    REDIS_HOST = 'localhost'
    REDIS_PORT = 6379
    if ONLINE:
        REDIS_PASSWORD = "lyarc123"
    else:
        REDIS_PASSWORD = None

# 主服务器的连接池
def get_redis_connection(db):
    retry_limit = 5  # 重试次数上限
    retry_delay = 5  # 重试延迟时间（秒）

    for attempt in range(1, retry_limit + 1):
        try:
            # 创建 Redis 连接池
            pool = redis.ConnectionPool(host=RedisConfig.REDIS_HOST, password=RedisConfig.REDIS_PASSWORD, port=RedisConfig.REDIS_PORT, db=db)
            remote_conn = redis.Redis(connection_pool=pool)

            # 如果成功执行 Redis 操作，则跳出重试循环
            return remote_conn
        except Exception as e:
            logging.error(f"连接失败，重试次数：{attempt}/{retry_limit}")
            logging.error(f"错误信息：{str(e)}")

            if attempt < retry_limit:
                # 等待一段时间后进行下一次重试
                time.sleep(retry_delay)
            else:
                # 达到重试次数上限仍然无法连接，则抛出异常或执行其他错误处理逻辑
                raise Exception("redis连接超过重试次数")

conn = get_redis_connection(0)
conn1 = get_redis_connection(1)