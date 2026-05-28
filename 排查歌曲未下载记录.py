from mongohelper import MongoDBManager

def find_and_update_missing_data():
    db_manager = MongoDBManager()

    # Step 1: 获取 download_logs 表中所有的 mid
    logs_mids_cursor = db_manager.find_many_document(
        collection="download_logs",
        query={},
        projection={"mid": 1, "_id": 0}
    )
    logs_mids = {doc['mid'] for doc in logs_mids_cursor}  # 使用集合提高查找效率

    print(f"Total mids in download_logs: {len(logs_mids)}")

    # Step 2: 查询 kuwo_music_all 表中所有的 mid，并且排除 in_redis=True 的记录
    redis_mids_cursor = db_manager.find_many_document(
        collection="kuwo_music_all",
        query={"in_redis": {"$ne": True}},  # 排除 in_redis=True 的记录
        projection={"mid": 1, "_id": 0}
    )
    redis_mids = {doc['mid'] for doc in redis_mids_cursor}  # 使用集合提高查找效率

    print(f"Total mids in kuwo_music_all with in_redis not True: {len(redis_mids)}")

    # Step 3: 找出那些在 download_logs 中存在，并且 in_redis 不是 True 的 mids
    missing_mids = logs_mids & redis_mids  # 交集：这些 mid 在 download_logs 和 in_redis != True 的记录中都存在
    print(f"Number of mismatched mids to update: {len(missing_mids)}")

    # Step 4: 更新 MongoDB，将这些 mids 的 in_redis 设置为 True
    if missing_mids:
        db_manager.update_many_document(
            collection="kuwo_music_all",
            query={"mid": {"$in": list(missing_mids)}},
            new_documents={"in_redis": True}
        )
        print(f"Updated {len(missing_mids)} mids in kuwo_music_all to set in_redis=True.")
    else:
        print("No mismatched mids found for update.")

if __name__ == '__main__':
    find_and_update_missing_data()
