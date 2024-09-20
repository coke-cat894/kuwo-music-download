import urllib.parse

import jsonpath
import scrapy
import json
import re
import time
import pymysql
from KuWoMusicSongs.items import songItem
from KuWoMusicSongs import settings
from GetSingers.generateUUDI import generate_uuid_v1

class GetsongsSpider(scrapy.Spider):
    name = "getKuwoSongs"
    allowed_domains = ["kuwo.cn"]
    base_url = "https://www.kuwo.cn/api/www/artist/artistMusic?artistid="
    host = settings.MYSQL_HOST
    user = settings.MYSQL_USER
    password = settings.MYSQL_PASSWORD
    database = settings.MYSQL_DATABASE

    def get_all_singer(self):
        sql = "select id,singer_id, page, remark from singer where status = 0 and platform = 'kuwo'"
        self.cursor.execute(sql)
        singer_list = self.cursor.fetchall()
        return singer_list

    def update_singer(self,id,page,status=None):
        page = str(page)
        if status == 'ok':
            sql = "update singer set page = %s ,status = %s where id = %s"
            self.cursor.execute(sql,(page,'1',id))
            self.db.commit()
        else:
            sql = "update singer set page = %s where id = %s"
            self.cursor.execute(sql,(page,id))
            self.db.commit()

    def start_requests(self):
        self.db = pymysql.connect(
            host=self.host,
            user=self.user,
            password=self.password,
            database=self.database,
            charset='utf8mb4'
        )
        self.cursor = self.db.cursor()

        singer_list = self.get_all_singer()
        reversed_song_list = singer_list[::-1]
        for singer in reversed_song_list[0:300]:
            id = singer[0]
            singer_id = singer[1]
            page = int(singer[2])
            remark = singer[3]
            # print("remark is ",remark)
            yield self.create_request(id,singer_id,page,remark)

        # 单个歌手信息测试
        # singer_all_mid = ["002J4UUk29y8BY"]
        # for singer_mid in singer_all_mid:
        #     page = 0
        #     yield self.create_request(singer_mid,page)

    def create_request(self,id,singer_id,page,remark):
        full_url = self.base_url + str(singer_id) + "&pn="+ str(page) +"&rn=100&httpsStatus=1&reqId="+generate_uuid_v1()+"&plat=web_www&from="
        # print(full_url)
        headers = {
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh-TW;q=0.9,zh;q=0.8,en-US;q=0.7,en;q=0.6',
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'Cookie': 'Hm_lvt_cdb524f42f0ce19b169a8071123a4797=1718075666; _ga=GA1.2.397145800.1718075668; _gid=GA1.2.232570157.1718075668; Hm_lpvt_cdb524f42f0ce19b169a8071123a4797=1718075939; Hm_Iuvt_cdb524f42f23cer9b268564v7y735ewrq2324=EYDS8ZfHdw422nDWHtXhWZk8tCDp76Gb; _gat=1; _ga_ETPBRPM9ML=GS1.2.1718075668.1.1.1718077637.60.0.0; Hm_Iuvt_cdb524f42f23cer9b268564v7y735ewrq2324=y3x2p5bGJSAGeKGF3KakXYCX56kTs3CM',
            'Pragma': 'no-cache',
            'Referer': 'https://www.kuwo.cn/singer_detail/5260',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
            'Secret': '6609cff1297d0e63ba5294a379d4f57a40bba9bf60a0f73f7dc33fe9b1b022ee02f75fb9',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
            'sec-ch-ua': '"Google Chrome";v="125", "Chromium";v="125", "Not.A/Brand";v="24"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"'
        }

        return scrapy.Request(
            url=full_url,
            method='GET',
            headers=headers,
            cookies=None,
            callback=self.parse,
            meta={'id': id, 'singer_id': singer_id, 'page': page, 'type': 'song', 'remark': remark}
        )

    def parse(self, response):
        data = json.loads(response.text)
        # print(data)
        id = response.meta['id']
        singer_id = response.meta['singer_id']
        page = response.meta['page']
        remark = response.meta['remark']

        song_list = data['data']['list']
        for songinfo in song_list:
            item = songItem()
            item['mid'] = songinfo['rid']
            item['song_name'] = songinfo['name']
            item['singer_name'] = songinfo['artist'].replace('&;','|')
            item['album_name'] = songinfo['album']
            item['publish_time'] = songinfo['releasedate']
            item['is_vip'] = songinfo.get('payInfo', {}).get('feeType', {}).get('vip', 0)
            item['remark'] = remark
            item['company'] = None
            item['music_index_7'] = None
            item['music_index_30'] = None
            item['cover'] = songinfo.get('pic', None)   # 封面默认的大小是120的比较小,后面下载的时候可以改这个数字，比如480或者960
            item['tag'] = songinfo.get('originalsongtype', None)
            item['song_link'] = f"https://www.kuwo.cn/play_detail/{item['mid']}"
            item['create_time'] = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
            print(item)
            yield item
        total_num = data['data']['total']

        # 判断是否有更多页面需要爬取
        if page * 100 < total_num:
            page += 1
            # 更新页码
            self.update_singer(id=id, page=page)
            yield self.create_request(id=id, singer_id=singer_id,page=page,remark=remark)
        else:
            # 更新状态
            self.update_singer(id=id, page=page, status='ok')

