import time
import uuid
import random
import os

# 定义用于生成UUID的变量
_last_timestamp = 0
_last_nsecs = 0
_node = None
_clock_seq = None


def generate_uuid_v1():
    global _last_timestamp, _last_nsecs, _node, _clock_seq

    # 初始化节点和时钟序列
    if _node is None or _clock_seq is None:
        _node = uuid.getnode() if uuid.getnode() is not None else random.getrandbits(48)
        _clock_seq = random.getrandbits(14)

    # 获取当前时间戳
    timestamp = int((time.time() * 1e7) + 122192928000000000)
    nsecs = _last_nsecs + 1

    # 处理时间回拨
    if timestamp <= _last_timestamp:
        _clock_seq = (_clock_seq + 1) & 0x3FFF

    if nsecs >= 1e4:
        nsecs = 0
        timestamp += 1

    _last_timestamp = timestamp
    _last_nsecs = nsecs

    # 构建UUID
    time_low = timestamp & 0xFFFFFFFF
    time_mid = (timestamp >> 32) & 0xFFFF
    time_hi_and_version = ((timestamp >> 48) & 0x0FFF) | (1 << 12)
    clock_seq_low = _clock_seq & 0xFF
    clock_seq_hi_and_reserved = (_clock_seq >> 8) | 0x80

    node = _node

    uuid_bytes = bytearray(16)
    uuid_bytes[0:4] = time_low.to_bytes(4, 'big')
    uuid_bytes[4:6] = time_mid.to_bytes(2, 'big')
    uuid_bytes[6:8] = time_hi_and_version.to_bytes(2, 'big')
    uuid_bytes[8] = clock_seq_hi_and_reserved
    uuid_bytes[9] = clock_seq_low
    uuid_bytes[10:] = node.to_bytes(6, 'big')

    return str(uuid.UUID(bytes=bytes(uuid_bytes)))


# 生成一个UUID v1
# print(generate_uuid_v1())
