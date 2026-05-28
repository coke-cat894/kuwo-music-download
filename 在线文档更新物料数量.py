from mongohelper import MongoDBManager
from pymongo import ASCENDING
db_manager = MongoDBManager()
from datetime import datetime, timedelta

# 获取今天的日期
today = datetime.utcnow()

# 计算上周六的日期（设置为 00:00:00）
last_week_saturday = datetime.combine(
    today - timedelta(days=today.weekday() + 2),  # 上周六
    datetime.min.time()  # 设置时间为 00:00:00
)
# 计算本周五的日期（设置为 23:59:59）
this_week_friday = datetime.combine(
    last_week_saturday + timedelta(days=7),  # 本周五
    datetime.max.time()  # 设置时间为 23:59:59
)

# 将日期转换为字符串格式（与 MongoDB 中存储的格式一致）
last_week_friday_str = last_week_saturday.strftime("%Y-%m-%d %H:%M:%S")
this_week_friday_str = this_week_friday.strftime("%Y-%m-%d %H:%M:%S")

# 查询上周五到本周五的下载数据
query = {
    "date_time": {
        "$gte": last_week_friday_str,  # 从上周五的 00:00:00 开始
        "$lte": this_week_friday_str  # 到本周五的 23:59:59 结束
    }
}

# 获取上周五到本周五之间的下载记录
downloads_last_week_to_this_week = db_manager.get_document_count('download_logs', query)
print(f"（{last_week_friday_str} 到 {this_week_friday_str}）下载的歌曲数量: {downloads_last_week_to_this_week}")

# 查询 in_redis 为 False 的数据数量
false_count = db_manager.get_document_count('kuwo_music_all', {"in_redis": False})
print(f'in_redis = False: {false_count}')



query = {"in_redis": {"$ne": True}}  # $ne 表示不等于
not_true_count = db_manager.get_document_count('kuwo_music_all', query)
print(f'in_redis 不为 True: {not_true_count}')




# 查询 download_logs 表中的总文档数量
total_count = db_manager.get_document_count('download_logs', {})
print(f'download_logs 总数: {total_count}')

# 查询 kuwo_music_all 表中的总文档数量
total_count = db_manager.get_document_count('kuwo_music_all', {})
print(f'kuwo_music_all 总数: {total_count}')

# 查询 download_logs 表中 status 为 'Success' 的文档数量
success_count = db_manager.get_document_count('download_logs', {"status": "Success"})
print(f'status 为 Success 的文档数量: {success_count}')

# 查询 download_logs 表中 status 为 'Failed' 的文档数量
failed_count = db_manager.get_document_count('download_logs', {"status": "Failed"})
print(f'status 为 Failed 的文档数量: {failed_count}')


# 查询 count 前五名的错误信息
# top_error_msgs = db_manager.group_top_error_msgs("download_logs", top_n=5)
#
# # 打印结果
# print("Top 5 Error Messages by Count:")
# for error in top_error_msgs:
#     print(f"Error Message: {error['_id']}, Count: {error['count']}")
