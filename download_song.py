import re
from datetime import datetime

import redis
import pymongo
import requests
import json
import os
from pydub import AudioSegment
import psutil
import sys  # 用于退出程序
# 连接 MongoDB
from KuWoMusicSongs.settings import MONGO_URI
from mongohelper import MongoDBManager
from utils.redisUtils import conn
from baiduNet.netUpload import BaiduApi
from utils.CONSTANT import BAIDU_UPLOAD_KEY

db_manager = MongoDBManager()
# mongo_client = pymongo.MongoClient(MONGO_URI,maxPoolSize=50,socketTimeoutMS=30000,connectTimeoutMS=3000)
mongo_collection = db_manager.db['kuwo_music_all']
download_log_collection = db_manager.db['download_logs'] # 新的下载记录表

# 连接 Redis
# redis_client = redis.StrictRedis(host='localhost', port=6379, db=0)
redis_client = redis.StrictRedis(host='36.133.31.239', port=6379, db=0,password='lyarc123')


#服务器IP 根据服务器不同进行更改
server_ip='127.0.0.1'

# 检查磁盘剩余空间的函数
def get_disk_free_space(path):
    try:
        disk_info = psutil.disk_usage(path)
        free_space = disk_info.free
        if free_space is not None:
            free_space_g = free_space / (1024 * 1024 * 1024)  # 转换为 GB
            print(f"当前磁盘剩余空间: {free_space_g:.2f} GB")
            return free_space_g
    except Exception as e:
        print(f"Error: {e}")
        return None

# 定义函数，用于清理非法文件名字符
def clean_filename(filename):
    # 正则表达式替换非法字符为下划线
    return re.sub(r'[\/:*?"<>|]', '_', filename)

# 确保文件夹存在
def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)

# 1. 从 MongoDB 中获取所有 mid、歌曲名、歌手名、专辑名 并存入 Redis，并标记已入库
def store_mid_to_redis():
    while True:
        # 查询单条未加入 Redis 的记录
        query = {"in_redis": {"$ne": True}}
        # projection = {"mid": 1, "song_name": 1, "singer_name": 1, "album_name": 1}
        document = db_manager.find_document('kuwo_music_all', query)

        if not document:  # 如果没有更多符合条件的记录，结束循环
            print("No more documents to process.")
            break

        # 提取字段
        mid = document.get('mid')
        song_name = document.get('song_name')
        singer_name = document.get('singer_name')
        album_name = document.get('album_name')

        if mid:
            # 将数据推送到 Redis
            redis_client.lpush('kuwo_mid_list', json.dumps(
                {"mid": mid, "song_name": song_name, "singer_name": singer_name, "album_name": album_name}))

            # 更新 MongoDB，标记为已加入 Redis
            db_manager.update_document(
                collection='kuwo_music_all',
                query={"mid": mid},
                new_document={"in_redis": True}
            )
        # 打印日志或进度
        print(f"Processed Mid: {mid}, Song: {song_name}, Singer: {singer_name}, Album: {album_name}")


# 下载歌曲封面
def download_cover(mid, song_name, singer_name, album_name):
    try:
        cookies = {
            'Hm_lvt_cdb524f42f0ce19b169a8071123a4797': '1726898968',
            'HMACCOUNT': '1852A30E2E3AA3AF',
            '_ga': 'GA1.2.1543482948.1726898968',
            '_gid': 'GA1.2.1556105178.1726898968',
            'Hm_lpvt_cdb524f42f0ce19b169a8071123a4797': '1726903752',
            '_gat': '1',
            'Hm_Iuvt_cdb524f42f23cer9b268564v7y735ewrq2324': 'EMpeFcXyJys46dFbKwEQkc88eEiTdZfa',
            '_ga_ETPBRPM9ML': 'GS1.2.1726902201.2.1.1726903806.53.0.0',
        }
        # 获取封面图片的 URL
        headers = {
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
            'Connection': 'keep-alive',
            'Referer': 'https://www.kuwo.cn/play_detail/412406660',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
            'Secret': '661dfbc757443052945cd3a57ddef74f43b8b4865c99a43f6cc512cde2dc03ed054df43d',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36',
            'sec-ch-ua': '"Google Chrome";v="129", "Not=A?Brand";v="8", "Chromium";v="129"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
        }
        params = (
            ('mid', mid),
            ('httpsStatus', '1'),
            ('reqId', '5408fdb0-77eb-11ef-b769-290886391b2f'),
            ('plat', 'web_www'),
        )
        response = requests.get('https://www.kuwo.cn/api/www/music/musicInfo', headers=headers, params=params,cookies=cookies,timeout=30)
        pic_data = response.json()
        pic_url = pic_data['data']['pic']

        # 下载封面图片
        today = datetime.now().strftime("%Y-%m-%d")
        pic_response = requests.get(pic_url)
        cover_dir = f'F:/酷我物料/{server_ip}/{today}/pic'
        # cover_dir = r'D:\酷我物料\pic'
        ensure_dir(cover_dir)
        cover_filename = f"{clean_filename(song_name)}_{clean_filename(singer_name)}_{clean_filename(album_name)}_{mid}.jpg"
        cover_path = os.path.join(cover_dir, cover_filename)
        with open(cover_path, 'wb') as cover_file:
            cover_file.write(pic_response.content)

        return cover_filename,cover_path  # 返回封面文件名
    except Exception as e:
        print(f"Failed to download cover for mid: {mid}, error: {e}")
        return None,None  # 下载失败


# 下载歌曲和歌词的函数
def download_song_and_lyrics(mid, song_name, singer_name, album_name):
    print(f"正在下载{mid}-{song_name}-{singer_name}歌曲")
    try:
        # 清理歌曲名、歌手名、专辑名，确保文件名合法
        clean_song_name = clean_filename(song_name)
        clean_singer_name = clean_filename(singer_name)
        clean_album_name = clean_filename(album_name)

        today = datetime.now().strftime("%Y-%m-%d")
        # 定义音频和歌词存储文件夹路径
        audio_dir = f'F:/酷我物料/{server_ip}/{today}/audio'
        lyrics_dir = f'F:/酷我物料/{server_ip}/{today}/lyrics'

        # 确保文件夹存在
        ensure_dir(audio_dir)
        ensure_dir(lyrics_dir)

        # 获取歌曲下载链接
        url = f"https://www.kuwo.cn/api/v1/www/music/playUrl?mid={mid}&type=music&httpsStatus=1&plat=web_www&from="
        payload = {}
        headers = {
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh-TW;q=0.9,zh;q=0.8,en-US;q=0.7,en;q=0.6',
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'Cookie': '_ga=GA1.2.397145800.1718075668; _gid=GA1.2.1372947358.1726715739; Hm_lvt_cdb524f42f0ce19b169a8071123a4797=1726715739,1726797907; HMACCOUNT=BAD93101C8E0D33C; Hm_lpvt_cdb524f42f0ce19b169a8071123a4797=1726798635; _gat=1; _ga_ETPBRPM9ML=GS1.2.1726797907.10.1.1726800253.60.0.0; Hm_Iuvt_cdb524f42f23cer9b268564v7y735ewrq2324=z6zthw6JAAWWfjMaE6eYBKPMnXAcWrYY; Hm_Iuvt_cdb524f42f23cer9b268564v7y735ewrq2324=GGJtSrXxAH5QNN3E7FjWXFi5k3zXDmrX',
            'Pragma': 'no-cache',
            'Referer': 'https://www.kuwo.cn/play_detail/165923393',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
            'Secret': '5966f1d679505e619f64f7c62dd0fc4c4df9948e75b1cc4a67d83afad1f43cd5038bd4b4',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
            'sec-ch-ua': '"Chromium";v="128", "Not;A=Brand";v="24", "Google Chrome";v="128"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"'
        }
        response = requests.request("GET", url, headers=headers, data=payload,timeout=30)
        song_data = response.json()

        # 检查是否有下载链接
        if 'data' not in song_data or 'url' not in song_data['data']:
            error_msg = song_data.get('msg', 'Unknown error')  # 获取错误原因
            print(f"Failed to download song or lyrics for mid: {mid}. Reason: {error_msg}")
            return None, None, None,None,None,None, error_msg  # 返回错误原因

        download_url = song_data['data']['url']  # 假设返回的数据格式

        # 下载音频并保留原始格式
        if download_url:
            song_response = requests.get(download_url)
            audio_filename = f"{clean_song_name}_{clean_singer_name}_{clean_album_name}_{mid}.mp3"
            audio_path = os.path.join(audio_dir, audio_filename)
            with open(audio_path, 'wb') as f:
                f.write(song_response.content)

        # 获取歌词
        lyrics_url = f"https://www.kuwo.cn/openapi/v1/www/lyric/getlyric?musicId={mid}&httpsStatus=1&reqId=754c1020-7638-11ef-aec5-87e5516a8fa4&plat=web_www&from="
        payload = {}
        headers = {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'zh-CN,zh-TW;q=0.9,zh;q=0.8,en-US;q=0.7,en;q=0.6',
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            # 'Cookie': '_ga=GA1.2.397145800.1718075668; Hm_lvt_cdb524f42f0ce19b169a8071123a4797=1726715739; HMACCOUNT=BAD93101C8E0D33C; _gid=GA1.2.1372947358.1726715739; Hm_Iuvt_cdb524f42f23cer9b268564v7y735ewrq2324=h3GthTdJy4XwDrT8jsGi28RF5mM8dCQB; Hm_lpvt_cdb524f42f0ce19b169a8071123a4797=1726717034; _ga_ETPBRPM9ML=GS1.2.1726715739.8.1.1726717035.36.0.0',
            'Pragma': 'no-cache',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Upgrade-Insecure-Requests': '1',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
            'sec-ch-ua': '"Chromium";v="128", "Not;A=Brand";v="24", "Google Chrome";v="128"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"'
        }

        # response = requests.request("GET", url, headers=headers, data=payload)
        lyrics_response = requests.get(lyrics_url,timeout=30)
        lyrics_data = lyrics_response.json()
        lrclist = lyrics_data.get('data', {}).get('lrclist', [])

        # 保存歌词
        lrc_filename = f"{clean_song_name}_{clean_singer_name}_{clean_album_name}_{mid}.lrc"
        lrc_path = os.path.join(lyrics_dir, lrc_filename)
        if lrclist:
            with open(lrc_path, 'w', encoding='utf-8') as lrc_file:
                for item in lrclist:
                    line_lyric = item['lineLyric']
                    time = item['time']
                    min_sec = int(float(time))  # 获取时间的分钟和秒
                    ms = int(float(time) * 1000) % 1000  # 获取毫秒部分
                    lrc_file.write(f"[{min_sec // 60:02d}:{min_sec % 60:02d}.{ms:03d}]{line_lyric}\n")

        # 下载封面图片（即使失败，音频和歌词部分仍然记录）
        cover_filename, cover_path = None, None
        try:
            cover_filename, cover_path = download_cover(mid, song_name, singer_name, album_name)
        except Exception as cover_error:
            print(f"封面下载失败: {cover_error}")  # 记录封面下载失败的原因，但不影响其他下载

        return audio_filename, lrc_filename, cover_filename,audio_path, lrc_path, cover_path,None  # 成功下载返回音频、歌词和封面文件名

    except Exception as e:
        print(f"Failed to download song or lyrics for mid: {mid}, error: {e}")
        return None, None, None,None,None,None,str(e)  # 下载失败



# 3. 记录下载明细,并在失败时记录具体原因
def record_download_details(mid, song_name, singer_name, album_name, audio_file, lyrics_file, img_file,audio_path, lyrics_path, img_path, error_msg=None):
    status = "Success" if audio_file else "Failed"
    # ip='127.0.0.1'
    today = datetime.now().strftime("%Y-%m-%d")
    log_entry = {
        "mid": mid,
        "song_name": song_name,
        "singer_name": singer_name,
        "album_name": album_name,
        "audio_file": audio_file,
        "lyrics_file": lyrics_file,
        "img_file": img_file,
        "audio_path": audio_path.strip("F:") if audio_path else audio_path,
        "lyrics_path": lyrics_path.strip("F:") if lyrics_path else lyrics_path,
        "img_path": img_path.strip("F:") if img_path else img_path,
        "status": status,
        "error_msg": error_msg, # 将失败原因记录在日志中
        "ip":server_ip,
        "date_time":today
    }
    download_log_collection.insert_one(log_entry)



# 将 mid 标记为“处理中”
def mark_mid_processing(mid, song_info):
    redis_client.hset('processing_mids', mid, json.dumps(song_info))

# 将 mid 从“处理中”列表中移除
def remove_mid_processing(mid):
    redis_client.hdel('processing_mids', mid)


# 上传文件到百度云
# def upload_files_to_baidu():
#     print("开始上传文件到百度云...")
#     baidu_api = BaiduApi(localFlag="1110acaebc2b96c9")  # 初始化百度云上传类
#     base_dir = f'F:/酷我物料/{server_ip}'
#
#     # 遍历 server_ip 文件夹中的所有日期文件夹
#     for date_folder in os.listdir(base_dir):
#         date_folder_path = os.path.join(base_dir, date_folder)
#
#         # 检查是否为目录
#         if os.path.isdir(date_folder_path):
#             # 遍历音频、歌词、封面文件夹，上传文件
#             for file_type in ['audio', 'lyrics', 'pic']:
#                 folder = os.path.join(date_folder_path, file_type)
#
#                 if os.path.exists(folder):
#                     for file_name in os.listdir(folder):
#                         file_path = os.path.join(folder, file_name)
#
#                         # 检查是否为文件
#                         if os.path.isfile(file_path):
#                             try:
#                                 # 上传文件到百度云指定目录，路径包含服务器IP和日期
#                                 remote_path = f"/apps/recordLive/{server_ip}/{date_folder}/{file_type}/{file_name}"
#                                 result = baidu_api.uploadFile(file_path, remotePth=remote_path)
#                                 print(f"{file_name} 上传结果: {result}")
#
#                                 if result.get('errno') == 0:  # 上传成功
#                                     os.remove(file_path)  # 上传成功后删除本地文件
#                                     print(f"{file_name} 已成功上传并删除本地文件")
#                                 else:
#                                     print(f"Failed to upload {file_name}. Error: {result}")
#                             except Exception as e:
#                                 print(f"Failed to upload {file_path} to Baidu cloud. Error: {e}")


# 主程序，从 Redis 中取出 mid 并下载
def main():
    count = 0  # 初始化歌曲下载计数
    # 处理未完成的任务
    processing_mids = redis_client.hgetall('processing_mids')
    if processing_mids:
        print(f"Found {len(processing_mids)} mids in processing. Retrying...")
        for mid, song_info_json in processing_mids.items():
            song_info = json.loads(song_info_json.decode('utf-8'))
            song_name = song_info.get('song_name')
            singer_name = song_info.get('singer_name')
            album_name = song_info.get('album_name')

            # 下载歌曲和歌词
            audio_file, lyrics_file, img_file, audio_path, lrc_path, cover_path, error_msg = download_song_and_lyrics(mid, song_name, singer_name, album_name)

            # 记录下载明细
            record_download_details(mid, song_name, singer_name, album_name, audio_file, lyrics_file, img_file,audio_path, lrc_path, cover_path, error_msg)

            # 下载完成后，移除 mid
            remove_mid_processing(mid)

    while True:
        data = redis_client.rpop('kuwo_mid_list')
        if data:
            song_info = json.loads(data.decode('utf-8'))  # 从 Redis 中读取的数据
            mid = song_info.get('mid')
            song_name = song_info.get('song_name')
            singer_name = song_info.get('singer_name')
            album_name = song_info.get('album_name')

            # 下载歌曲和歌词
            audio_file, lyrics_file,img_file, audio_path, lrc_path, cover_path,error_msg= download_song_and_lyrics(mid, song_name, singer_name, album_name)

            # 记录下载明细
            record_download_details(mid, song_name, singer_name, album_name, audio_file, lyrics_file,img_file,audio_path, lrc_path, cover_path,error_msg)
            # # 增加计数器
            # count += 1
            #
            # # 每下载50首歌曲，检查一次磁盘空间
            # if count % 50 == 0:
            #     free_space = get_disk_free_space('F:')
            #     if free_space is not None and free_space < 15:
            #         print("磁盘剩余空间不足 15GB，停止下载并上传文件到百度云...")
            #         upload_files_to_baidu()  # 开始上传服务器中所有日期文件夹的文件
            #         sys.exit(0)  # 停止下载

        else:
            print("No more mids to process.")
            break


if __name__ == '__main__':
    store_mid_to_redis()  # 将 MongoDB 中的 mid、歌曲名、歌手名、专辑名存入 Redis
    # main()  # 开始从 Redis 中取出 mid 进行下载

