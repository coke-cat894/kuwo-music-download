import datetime
import os
import sys
current_work_dir = os.path.dirname(__file__)
sys.path.append(current_work_dir)

from pymongo.errors import ConnectionFailure
from typing import Optional, Dict, List, Any
from pymongo.database import Database
from pymongo import MongoClient
from loguru import logger
from bson.objectid import ObjectId
from mongo_config import MONGO_URI, MONGO_DATABASE
from datetime import datetime, time

class MongoDBManager:
    """
    MongoDB管理
    """

    def __init__(self, db_name=None):
        """
        初始化连接信息
        :param db_name: 数据库名,若不指定则使用默认数据库名 arc 数据库
        """
        self.uri = MONGO_URI
        self.db_name = MONGO_DATABASE
        self.client: Optional[MongoClient] = None
        self.db: Optional[Database] = None
        self.connect()


    def __new__(cls, *args, **kwargs):
        if not hasattr(cls, 'inst'):  # 单例
            cls.inst = super(MongoDBManager, cls).__new__(cls, *args, **kwargs)
        return cls.inst

    def connect(self):
        """
        连接数据库
        :return:
        """
        try:
            if self.client is None:
                self.client = MongoClient(self.uri)
                self.db = self.client[self.db_name]
                # 进行ping测试以确保连接成功
                self.db.command('ping')
                logger.info('MongoDB Connection Successful.')
                return True
        except ConnectionFailure:
            logger.info('MongoDB Connection Failed.')
            self.client = None
            self.db = None
            return False
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            self.client = None
            self.db = None
        return False

    def close(self):
        """
        关闭数据库连接
        :return:
        """
        try:
            self.client.close()
            logger.info('MongoDB Connection Close Successful.')
        except ConnectionFailure:
            logger.info('MongoDB Connection Failed.')

    def insert_document(self, collection: str, document: dict):
        """
        插入单个文档
        :param collection: 集合名
        :param document: 文档
        :return: MongoDB Object ID
        """
        result = self.db[collection].insert_one(document)
        return result.inserted_id

    def insert_many_document(self, collection: str, documents: list, ordered=False):
        """
        插入多个文档
        :param collection: 集合名
        :param documents: 文档列表
        :param ordered: 非顺序插入,某个文档插入失败，MongoDB 也会继续尝试插入后续的文档
        :return: MongoDB Object ID List
        """
        try:
            result = self.db[collection].insert_many(documents, ordered=ordered)
            return result.inserted_ids
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
    def find_document(self, collection: str, query: dict):
        """
        查找单个文档
        :param collection: 集合名
        :param query: 查找条件
        :return: 返回文档
        """
        result = self.db[collection].find_one(query)
        return result

    def find_many_document(self, collection: str, query: dict):
        """
        查找多个文档
        :param collection: 集合名
        :param query: 查找条件
        :return: 返回文档列表
        """
        cursor = self.db[collection].find(query)
        documents = list(cursor)  # 将cursor对象转换为列表
        return documents

    def find_paginate(self, collection: str, page: int = 1, page_size: int = 10, query=None,
                      sort: Optional[Dict[str, int]] = None) -> List[Dict[str, Any]]:
        """
        分页查询文档
        :param collection: 集合名
        :param page: 起始页
        :param page_size: 分页大小
        :param query: 查询条件
        :param sort: 排序条件
        :return: 文档列表
        """
        if query is None:
            query = {}
        skip = (page - 1) * page_size  # 计算跳过的文档数量
        try:
            # 执行查询
            cursor = self.db[collection].find(query).skip(skip).limit(page_size)
            if sort:  # 应用排序
                cursor = cursor.sort(sort)
            result = list(cursor)
            return result
        except Exception as e:
            print(f"分页查询异常: {e}")
            return []

    def update_document(self, collection: str, query: dict, new_document: dict, upsert: bool = False):
        """
        更新文档
        :param collection: 集合名
        :param query: 查找条件
        :param new_document: 新文档
        :param upsert: 查询条件未匹配到任何现有文档时，是否应该插入一个新的文档
        :return: modified_count
        """
        result = self.db[collection].update_one(query, {"$set": new_document}, upsert=upsert)
        return result.modified_count

    def update_many_document(self, collection: str, query: dict, new_documents: list, upsert: bool = False):
        """
        更新多个文档
        :param collection: 集合名
        :param query: 查找条件
        :param new_documents: 新文档
        :param upsert: 查询条件未匹配到任何现有文档时，是否应该插入一个新的文档
        :return: modified_count
        """
        result = self.db[collection].update_many(query, {"$set": new_documents}, upsert=upsert)
        return result.modified_count

    def delete_document(self, collection: str, query: dict):
        """
        删除文档
        :param collection: 集合名
        :param query: 查找条件
        :return: deleted_count
        """
        result = self.db[collection].delete_one(query)
        return result.deleted_count

    def delete_many_document(self, collection: str, query: dict):
        """
        删除多个文档
        :param collection: 集合
        :param query: 查找条件
        :return: deleted_count
        """
        result = self.db[collection].delete_many(query)
        return result.deleted_count

    def find_document_by_id(self, collection: str, id: str):
        """
        根据id查找文档
        :param collection: 集合名
        :param id: 文档id
        :return: 返回文档
        """
        result = self.db[collection].find_one({"_id": ObjectId(id)})
        return result

    def update_document_by_id(self, collection: str, id: str, new_document: dict, upsert: bool = False):
        """
        根据id更新文档
        :param collection: 集合名
        :param id: 文档id
        :param new_document: 新文档
        :param upsert: 查询条件未匹配到任何现有文档时，是否应该插入一个新的文档
        :return: modified_count
        """
        result = self.db[collection].update_one({"_id": ObjectId(id)}, {"$set": new_document}, upsert=upsert)
        return result.modified_count

    def get_document_count(self, collection: str, query):
        """
        获取集合中符合条件的文档数量
        :param collection: 集合名
        :param query: 查找条件
        :return: 文档数量
        """
        count = self.db[collection].count_documents(query)
        return count

    def group_top_error_msgs(self, collection_name: str, top_n: int = 5):
        """
        查询出现次数前 N 名的错误信息
        :param collection_name: 集合名
        :param top_n: 返回的前 N 名错误信息
        :return: 分组统计结果
        """
        try:
            # 聚合管道
            pipeline = [
                {
                    "$group": {
                        "_id": "$error_msg",  # 按 error_msg 字段分组
                        "count": {"$sum": 1}  # 统计每个 error_msg 的数量
                    }
                },
                {
                    "$sort": {"count": -1}  # 按出现次数降序排序
                },
                {
                    "$limit": top_n  # 限制返回结果数量
                }
            ]
            # 执行聚合查询
            results = self.db[collection_name].aggregate(pipeline)
            return list(results)  # 将结果转换为列表返回
        except Exception as e:
            logger.error(f"Error in group_top_error_msgs: {e}")
            return []
if __name__ == '__main__':
    from urllib.parse import quote_plus

    # db_host = '192.168.11.174'
    # db_port = 27017
    # db_name = 'uaa'
    # user = quote_plus('root')
    # password = quote_plus('mqjc@123')
    # uri = f"mongodb://{user}:{password}@{db_host}:{db_port}?authSource=admin"

    db = MongoDBManager()
    # collection=db['huawei_status']
    # for i in collection.find({}, {"contentExInfo.albumName": 1, "_id": 0}):
    #     print(i)
    # db.update_many_document(collection='music', query={}, new_documents={"is_searched" : "no"})
    # query = {'list_update_time': '2024年10月12日'}
    query = {}
    # projection = {
    #     'contentExInfo.albumName': 14636676,
    # }

    docments = db.find_many_document('huawei_status',query)
    # db.delete_many_document('music_detail', query)
    for i in docments:
        a = i['contentExInfo']
        b= a['artistNames']
        print(b)


    # docments = db.find_many_document('music_detail', {"platform":'抖音音乐榜qq翻唱'})
    # for i in docments:
    #     print(i)


    # docments = db.find_many_document('music_detail', {"create_time":{"$gte": '2024-07-01 00:00:00', "$lte": "2024-07-01 23:59:59"},"platform":"抖音音乐榜qq翻唱"})
    # for i in docments:
    #     print(i)


    # docments = db.find_many_document('music_detail', {})
    # for i in docments:
    #     print(i)
    # music_search_result = db.find_many_document('music_detail', {
    #     "create_time": {"$gte": '2024-06-28 00:00:00', "$lte": "2024-06-28 23:59:59"},
    #     "platform": 'qq音乐热歌榜qq翻唱'
    # })
    # print(music_search_result)
    # db.delete_many_document('music',{})
    # db.delete_many_document('music_detail',{})
    # # 查看所有集合
    # collections = db.list_collection_names()
    # print("Collections:", collections)

    # song = db.find_document(collection='kuwo_music_all', query={'song_name': '罗刹海市'})
    # print(song)
    # db = MongoDBManager()
    # 测试单例模式
    # print(db)
    # doc = {'mid': 345656594, 'song_name': '罗刹海市', 'singer_name': '老姜食话', 'album_name': '', 'publish_time': '', 'is_vip': '1', 'remark': '华语男', 'company': None, 'music_index_7': None, 'music_index_30': None, 'tag': 0}

    # db.insert_document(collection='kuwo_music_all', document=doc)
    # query = {
    #     'create_time': {'$gte': '2024-06-21 00:00:00', '$lte': '2025-01-01 23:59:59'}
    # }
    # song = db.find_many_document(collection='qishui_music_rank', query=query)
    # print(song)
    # db.insert_document('')
    # song = db.find_document_by_id(collection='qishui_music_rank', id='667520a961db163ce93af9e7')
    # print(song.get('song_name'))
    # song = db.update_document_by_id(collection='qishui_music_rank', id='667520a961db163ce93af9e7', new_document={"huawei_online":"yes"})
    # print(song)

    # 获取上周开始和结束的时间
    # today = datetime.now()
    # last_week_start = today - timedelta(days=today.weekday() + 7)
    # last_week_end = last_week_start + timedelta(days=7)
    # #
    # query = {
    #     "create_time": {
    #         "$gte": last_week_start.strftime("%Y-%m-%d %H:%M:%S"),
    #         "$lt": last_week_end.strftime("%Y-%m-%d %H:%M:%S")
    #     },
    #     "is_searched": 'yes'
    # }

    today_start = datetime.combine(datetime.utcnow().date(), time.min)
    query = {"create_time": {"$gte": today_start.strftime("%Y-%m-%d %H:%M:%S")}, "is_searched": 'yes'}
    # today_rank_list = db.find_many_document('kuaishou_music', query)
    today_rank_list = db.delete_many_document('kuaishou_music', query)
    # for i in today_rank_list:
    #     print(i)
    # today_start = datetime.datetime.combine(datetime.datetime.utcnow().date(), datetime.time.min)
    # query = {"create_time": { "$gte": today_start.strftime("%Y-%m-%d %H:%M:%S")}, "is_searched": 'no'}
    # today_rank_list = db.find_many_document('music',  query)
    # for i in today_rank_list:
    #     print(i)