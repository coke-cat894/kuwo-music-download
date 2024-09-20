# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html
import time
from pymongo import MongoClient, errors
import pymysql
# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem
import logging

logger = logging.getLogger(__name__)

# 保存歌曲信息管道
class GetsonglistPipeline:
    def __init__(self, host, user, password, database):
        self.host = host
        self.user = user
        self.password = password
        self.database = database

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            host = crawler.settings.get('MYSQL_HOST'),
            user = crawler.settings.get('MYSQL_USER'),
            password = crawler.settings.get('MYSQL_PASSWORD'),
            database = crawler.settings.get('MYSQL_DATABASE')
        )

    def open_spider(self, spider):
        self.db = pymysql.connect(
            host=self.host,
            user=self.user,
            password=self.password,
            database=self.database,
            charset='utf8mb4'
        )
        self.cursor = self.db.cursor()


    def close_spider(self, spider):
        self.db.close()


    def process_item(self, item, spider):

        if self.check_exist(item['mid']):
            raise DropItem("%s--重复爬取，跳过保存.." % str(item['mid']))
        else:
            sql = """
            INSERT INTO kuwo_music_all(platform,mid, song_name, singer_name, album_name,publish_time,explicit_record_company,song_link,music_index_7,music_index_30,is_vip,create_time,language,tag)
            VALUES (%s,%s, %s, %s, %s, %s,%s,%s,%s,%s,%s,%s,%s,%s)
            """
            platform = "kuwo"
            song_link = f"https://www.kuwo.cn/play_detail/{item['mid']}"
            create_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
            self.cursor.execute(sql, (
                platform,
                item['mid'],
                item['song_name'],
                item['singer_name'],
                item['album_name'],
                item['publish_time'],
                item['company'],
                song_link,
                item['music_index_7'],
                item['music_index_30'],
                item['is_vip'],
                create_time,
                item['remark'],
                item['tag']
            ))
            self.db.commit()
            logger.info('插入成功...')
        return item

    # 判断歌曲信息是否已经保存
    def check_exist(self,mid):
        sql = """
        select * from kuwo_music_all where mid = %s
        """
        self.cursor.execute(sql, (mid))
        if self.cursor.fetchone():
            return True
        else:
            return False



class MongoPipeline(object):
    collection_name = 'kuwo_music_all'  # 这里的地方是连接的数据库表的名字

    def __init__(self, mongo_uri, mongo_db):
        self.mongo_uri = mongo_uri
        self.mongo_db = mongo_db

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            mongo_uri=crawler.settings.get('MONGO_URI'),  # get中有两个参数，一个是 配置的MONGO_URL ，另一个是localhost
            mongo_db=crawler.settings.get('MONGO_DATABASE', 'arc'),  # 这里的两个参数,第一个是数据库配置的.第二个是它的表的数据库的名字
        )

    def open_spider(self, spider):
        self.client = MongoClient(self.mongo_uri)
        self.db = self.client[self.mongo_db]

    def close_spider(self, spider):
        self.client.close()

    def process_item(self, item, spider):
        try:
            self.db[self.collection_name].insert_one(dict(item))
            # print("Document inserted successfully.")
        except errors.DuplicateKeyError:
            logger.info("重复插入，跳过....")
            # print("Duplicate key error: Document with this 'name' already exists.")

        return item