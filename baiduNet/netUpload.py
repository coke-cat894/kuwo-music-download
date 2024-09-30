# -*- coding: utf-8 -*-
import sys
import os
curPath = os.path.abspath(os.path.dirname(__file__))
rootPath = os.path.split(curPath)[0]
sys.path.insert(0, rootPath)
import datetime
import hashlib
import time
from concurrent.futures import ThreadPoolExecutor, ALL_COMPLETED, wait
import traceback
from baiduNet.separateAudio import separate_audio_from_video
from utils.CONSTANT import BAIDU_UPLOAD_KEY, LOCAL_IP, WEBHOOK, BAIDU_ACCESS_TOKEN, \
    BAIDU_NET_SERVER_STOP_UPLOAD, remote_baidu_value, remote_mysql_update_live_path
from utils.logConfig import log_baidu as logging
import requests, os, json

from utils.msgUtils import wechat_warning_base
from utils.redisUtils import conn
from utils.util import remote_request
# from baiduNet.getcode import SVIP_LIMIT_SIZE as LIMIT_SIZE
TIMEOUT = 60

# baiduNet
class BaiduApi:
    '''
    逻辑详情见百度云开发者接口介绍 https://pan.baidu.com/union/doc/3ksg0s9ye
    每个接口都需要access_token验证
    获取access_token流程如下
    1.远程服务端redis中获取，获取， 如果没有调用refresh_access_token_get_accss_token_url重新生成 access_token
    2.access_token过期时间为30天，过期后需要使用refresh_token （有效期10年) 重新生成
    3. 如果redis中获取到access_token,需要检查是否过期，如果过期，需要重新生成
    '''
    # todo 百度云账号读取进行加密
    def __init__(self, localFlag=None):
        self.localFlag = localFlag
        # refresh_token 过期时间10年
        self.access_token_dict = self.get_access_token()
        self.access_token = self.access_token_dict["access_token"]

    def get_access_token(self):
        data = {"options": "get", "redis_key": BAIDU_ACCESS_TOKEN, "ip": "ip"}
        if self.localFlag:
            data = {"androidId": self.localFlag}
        else:
            data = {}
        responseJson = remote_request(url=remote_baidu_value, data=data)
        logging.info(f"百度云获取access_token结果为:{responseJson}")
        access_token = responseJson.get("data")
        if not access_token:
            wechat_warning_base(f"{LOCAL_IP}获取百度账号信息",
                                f"获取账号信息接口{remote_baidu_value}返回值异常:{responseJson}", WEBHOOK)
            raise Exception(f"{remote_baidu_value}接口没有返回百度云账号信息")
        access_token = self.check_access_token(access_token)
        return access_token

    def check_access_token(self, access_token_dict):
        '''
        access_token 过期时间为30天，每次任务开始前要检查是否过期，过期进行更新
        :param access_token_dict: access_token_dict 保存的access_token 信息， 从./baidu_config.json里可以看到信息
        :return:
        '''
        time_now = int(time.time())
        expires_date = access_token_dict.get("expires_date", 0)
        if time_now >= expires_date:
            logging.info(f"{time_now}-{expires_date}access_token过期，重新请求获取")
            access_token_dict = self.get_access_token()
            return access_token_dict
        else:
            return access_token_dict

    # def create_access_token(self):
    #     '''
    #     从服务端获取url，发送请求给百度云获取access_token
    #     :return:
    #     '''
    #     request_data = {"options": "get", "redis_key": "baidu_net_account"}
    #     responseJson = remote_request(url=remote_baidu_value, data=request_data)
    #     logging.info(f"百度云获取refresh_access_token参数:{request_data}结果为:{responseJson}")
    #     responseJson = responseJson.get("data")
    #     responseJson = json.loads(responseJson)
    #     refresh_access_token_get_accss_token_url = responseJson.get("refresh_access_token_get_accss_token_url")
    #     time_now = int(time.time())
    #     data = requests.get(refresh_access_token_get_accss_token_url)
    #     if data.status_code != 200:
    #         raise ValueError(data.content)
    #
    #     expires_in = data.json().get("expires_in")
    #     expires_date = time_now + expires_in
    #     save_info = data.json()
    #     save_info["expires_date"] = expires_date
    #     data = {"options": "set", "redis_key": BAIDU_ACCESS_TOKEN, "save_value": save_info}
    #     responseJson = remote_request(url=remote_baidu_value, data=data)
    #     logging.info(f"百度云生成access_token参数:{save_info}结果为:{responseJson}")
    #     return save_info



    def _api(self, url, data):
        return requests.post(f"https://pan.baidu.com{url}", data=data, params={
            "access_token": self.access_token
        }, timeout=TIMEOUT)

    def _md5(self, data):
        return hashlib.md5(data).hexdigest()

    def precreate(self, block_list, fileSize, path):
        data = self._api("/rest/2.0/xpan/file?method=precreate", data={
            "path": path,
            'rtype': '1',
            "size": fileSize,
            "isdir": 0,
            "block_list": json.dumps(block_list),
            "autoinit": 1
        })
        if data.status_code != 200:
            raise ValueError(data.content)
        return data.json()

    def superfile2(self, precreateData, block_data, block_list):
        result_list = []
        logging.info(f"文件分段个数:{len(block_data)}")
        with ThreadPoolExecutor(max_workers=4) as pool:
            for i in precreateData['block_list']:
                file_i = block_data[i]
                process_result = pool.submit(lambda p: process_superfile2(*p), [self.access_token, precreateData, file_i, i])
                result_list.append(process_result)

            wait(result_list, return_when=ALL_COMPLETED)
            for process_result in result_list:
                i, m5 = process_result.result()
                block_list[i] = m5
            return block_list

    def process_superfile2(self, precreateData, file_i, i):
        for m in range(10):
            try:
                logging.info(f"文件:{precreateData.get('path')} 标号:{i}开始上传")
                data = requests.post("https://d.pcs.baidu.com/rest/2.0/pcs/superfile2?method=upload",
                                     params={
                                         "access_token": self.access_token,
                                         "method": "upload",
                                         "type": "tmpfile",
                                         "path": precreateData["path"],
                                         "uploadid": precreateData["uploadid"],
                                         "partseq": i
                                     },
                                     files=[
                                         ("file", file_i)
                                     ]
                                     , timeout=TIMEOUT)
                if data.status_code != 200:
                    logging.info(f"标号:{i}-百度返回{data.status_code}")
                    raise ValueError(data.content)

                m5 = data.json()["md5"]
                if not m5:
                    raise ValueError(data.content)

                return i, m5
            except Exception as ee:
                logging.error(f"标号:{i}异常:{ee}")



    def uploadFile(self, path, remotePth="/apps/recordLive/test/"):

        fileSize = os.path.getsize(path)
        if fileSize == 0:
            return "文件为空"
        block_list = []
        block_data = []
        with open(path, "rb") as f:
            while True:
                buffer = f.read(4*1024*1024)
                if not buffer:
                    break
                block_list.append(self._md5(buffer))
                block_data.append(buffer)

        # ATestApp
        path = remotePth + os.path.basename(path)

        updata = self.precreate(block_list, fileSize, path)

        updata["path"] = path

        block_list = self.superfile2(updata, block_data, block_list)
        data2 = requests.post("https://pan.baidu.com/rest/2.0/xpan/file?method=create", params={
            "access_token": self.access_token
        },
                              data={
                                  "path": updata["path"],
                                  "size": fileSize,
                                  "isdir": 0,
                                  "block_list": json.dumps(block_list),
                                  "uploadid": updata["uploadid"],
                                  "rtype": 3
                              }, timeout=TIMEOUT)
        if data2.status_code != 200:
            raise ValueError(data2.content)
        return data2.json()

    def upDir(self, dir, remotePth):
        for home, dirs, files in os.walk(dir):
            for filename in files:
                f = os.path.abspath(os.path.join(home, filename))
                r = os.path.normpath(os.path.join(remotePth, "." + home.replace(dir, "").replace("\\", "/"))).replace(
                    "\\", "/")
                print(self.uploadFile(f, r))


def process_superfile2(access_token, precreateData, file_i, i):
    for m in range(10):
        try:
            logging.info(f"文件:{precreateData.get('path')} 标号:{i}开始上传")
            data = requests.post("https://d.pcs.baidu.com/rest/2.0/pcs/superfile2?method=upload",
                                 params={
                                     "access_token": access_token,
                                     "method": "upload",
                                     "type": "tmpfile",
                                     "path": precreateData["path"],
                                     "uploadid": precreateData["uploadid"],
                                     "partseq": i
                                 },
                                 files=[
                                     ("file", file_i)
                                 ]
                                 , timeout=TIMEOUT)
            if data.status_code != 200:
                logging.info(f"标号:{i}-百度返回{data.status_code}")
                raise ValueError(data.content)

            m5 = data.json()["md5"]
            if not m5:
                raise ValueError(data.content)

            return i, m5
        except Exception as ee:
            logging.error(f"标号:{i}第{m+1}次异常:{ee}")

        if m >= 9:
            raise Exception(f"标号:{i}第{m}次返回值异常")
# def upload_file_to_baidu_net():
#     a = BaiduApi(localFlag="1110acaebc2b96c9")
#     # 上传目录
#     # a.upDir(r"E:/code/test", "/code/2022-10-14/")
#     # 上传文件"
#     while True:
#         # 开始前检查是否有停线标识位，如果有的话停止任务
#         if conn.get(BAIDU_NET_SERVER_STOP_UPLOAD):
#             conn.set(BAIDU_NET_SERVER_STOP_UPLOAD, 1)
#             break
#         data_json = conn.lpop(BAIDU_UPLOAD_KEY)
#         try:
#             if data_json:
#                 data = json.loads(data_json)
#                 logging.info(f"任务开始:{data}")
#                 # 任务开始前要检查下access_token 是否过期，过期重新请求
#                 a.access_token_dict = a.check_access_token(a.access_token_dict)
#                 a.access_token = a.access_token_dict["access_token"]
#                 # live_save_id = data.get("live_save_id")
#                 # file_path = data.get("file_path")
#                 # file_size = data.get("file_size")
#                 # file_create_time = data.get("file_create_time")
#                 # if not file_create_time:
#                 #     file_create_time = datetime.datetime.now().date().strftime("%Y%m%d")
#                 # base_name = os.path.basename(file_path)
#                 # platform = base_name.split("_")[0]
#                 #
#                 # if file_size >= LIMIT_SIZE * 1024 * 1024 * 1024:
#                 #     logging.info(f"{LOCAL_IP}-{data}上传文件时，文件大小为:{file_size/(1024 * 1024 * 1024)}G")
#                 #     wechat_warning_base(f"{LOCAL_IP}-{data}上传文件", f"文件大小为:{file_size/(1024 * 1024 * 1024)}G", WEBHOOK)
#                 #     continue
#                 # else:
#                 #     logging.info(f"开始时间:{datetime.datetime.now()}-{data}")
#                 #     before_upload = int(time.time())
#                 upload_result = a.uploadFile(file_path, remotePth=f"/apps/recordLive/{platform}/{file_create_time}/")
#                 logging.info(f"{file_path}-上传结果为:{upload_result}")
#                 errno = upload_result.get("errno")
#                 if errno != 0:
#                     wechat_warning_base(f"{LOCAL_IP}上传文件返回值异常", f"{errno}", WEBHOOK)
#                     logging.error(f"{LOCAL_IP}上传文件返回值异常--errno:{errno}")
#                     conn.lpush(BAIDU_UPLOAD_KEY, json.dumps(data_json))
#                     update_request_data = {"id": live_save_id, "net_upload_status": errno}
#
#                 # 上传成功删除本地视频
#                 else:
#                     net_upload_status = upload_audio(a, file_path, platform, file_create_time)
#                     # 文件上传，更新live_save_path_multi表，百度云上传的状态标识
#                     update_request_data = {"id": live_save_id, "net_upload_status": net_upload_status}
#                     logging.info(f"文件上传成功，正在删除{file_path}")
#                     s.remove(file_path)
#                 remote_request(url=remote_mysql_update_live_path, data=update_request_data)
#                 after_upload = int(time.time())
#                 time_sub = after_upload - before_upload
#                 logging.info(time_sub)
#                 logging.info(f"结束时间:{datetime.datetime.now()}-{data}")
#             else:
#                 time.sleep(5)
#         except Exception as ee:
#             conn.lpush(BAIDU_UPLOAD_KEY, data_json)
#             logging.error(f"{LOCAL_IP}上传文件报错--error:{ee}")
#             # wechat_warning_base(f"{LOCAL_IP}上传文件报错", f"{ee}", WEBHOOK)


 # 上传成功分离audio再次上传，并删除本地视频
def upload_audio(bdapi:BaiduApi, video_path, platform, file_create_time):

    try:
        audio_path = separate_audio_from_video(video_path)
        if not audio_path:
            net_upload_status = 2
        else:
            # 如果成功分离出音频，需要上传百度云
            audio_upload_result = bdapi.uploadFile(audio_path,
                                               remotePth=f"/apps/recordLive/audio/{platform}/{file_create_time}/")
            logging.info(f"{audio_path}-上传结果为:{audio_upload_result}")
            audio_errno = audio_upload_result.get("errno")
            if audio_errno != 0:
                wechat_warning_base(f"{LOCAL_IP}上传文件返回值异常", f"{audio_errno}", WEBHOOK)
                logging.error(f"{LOCAL_IP}上传文件返回值异常--errno:{audio_errno}")
                net_upload_status = 2
            else:
                net_upload_status = 1
                logging.info(f"文件上传成功，正在删除{audio_path}")
                os.remove(audio_path)
    except Exception as ee:
        logging.error(traceback.format_exc())
        net_upload_status = 2
    return net_upload_status


if __name__ == '__main__':
    # upload_file_to_baidu_net()
    print('1')