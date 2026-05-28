from mongohelper import MongoDBManager


def count_in_redis_false():
    db_manager = MongoDBManager()

    # 查询条件：in_redis 为 False
    query = {"in_redis": False}

    # 统计符合条件的文档数量
    count = db_manager.get_document_count('kuwo_music_all', query)

    print(f"Number of records where in_redis is False: {count}")
    return count


if __name__ == '__main__':
    # count_in_redis_false()
    db_manager = MongoDBManager()
    true_count = db_manager.get_document_count('kuwo_music_all', {"in_redis": True})
    false_count = db_manager.get_document_count('kuwo_music_all', {"in_redis": False})
    missing_count = db_manager.get_document_count('kuwo_music_all', {"in_redis": {"$exists": False}})

    download_count = db_manager.get_document_count('download_logs',{})

    print(f"in_redis = True: {true_count}")
    print(f"in_redis = False: {false_count}")
    print(f"in_redis missing: {missing_count}")
    print(f'download_log_count = {download_count}')