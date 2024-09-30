# -*- coding: utf-8 -*-
import os
import sys
import time
import traceback

sys.path.append(os.path.dirname(__file__))
ROOT_PATH = os.path.dirname(os.path.dirname(__file__))

ONLINE = True
ONLINE_TEST = False
import requests
access_key = "6b5ad87b61718c390d63c13cceb89e3d"
access_secret = "Z14HM8FHqC3ZmIGKCRVeSyGuqHx5yjyPnT3DCJAr"

# 主从服务通讯加盐参数
SALT = "ca1860c8c1fb483280869765023fa977"


cookie_key = "cookie"
# lock_start_ready = "start_ready"  # 准备启动
# lock_start = "ready_accept_start"  # 接收启动命令
lock_time_limit_starting = "time_limit_starting" # 录屏超过一个小时结束录屏后正在启动中
lock_starting = "starting"  # 启动中
lock_start_end = "start_end"  # 启动结束
# lock_stop_ready = "stop_ready"  # 准备好等待停止
lock_stop = "ready_accept_stop"  # 接收停止命令
lock_stop_end = "stop_end"  # 停止结束
lock_error = "error"  # 未知异常
lock_cookie_error = "cookie_error"  # cookie异常
lock_auth_error = "no_auth_error"  # 没有权限观看
lock_page_error = "page_error"  # 页面没有视频页
lock_frequent_refresh = "frequent_refresh_error"

# 每个服务器上记录录屏状态的redis key 上面是redis值
flag_key = "live_task_process"  # 标志key
# 主服务中存放定时任务筛出的开播直播间的redis key
live_task_key = "live_task"  # 直播任务数据
# 每个服务器上设置每次只能有一个chrome打开的redis 锁
live_task_lock = "live_task_lock"  # 多个直播任务进来时锁住每次只操作一个

if ONLINE_TEST:
    hot_live_task_key = "test_hot_live_task"
    saved_live_task_key = "test_saved_living_task"

else:
    # 根据人气进行排名
    hot_live_task_key = "hot_live_task"
    # 保存的开播列表
    saved_live_task_key = "saved_living_task"

top_priority = "top_priority"

# zset结构获取前加锁
hot_request_lock_name = 'hot_living_request_lock'

# 微信报警 token值
WEBHOOK = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=4b8539c7-e8e3-4689-95a1-4bf47430aaca"


# 直播流数据存储
stream_live_list = "stream_live_list"  # 待遍历直播流列表
stream_live_task = "stream_live_task"  # 需要接口录屏的直播任务列表

if ONLINE:
    new_master_server_ip = "36.137.187.55"
    # new_master_server_ip = "49.65.102.211"
else:
    new_master_server_ip = "localhost"

if ONLINE_TEST:
    port = 5005
else:
    port = 5000


# 百度网盘上传redis key
BAIDU_UPLOAD_KEY = "baidu_net_key"

# 添加上线标识
STARTING_ONLINE = "STARTING_ONLINE"
BAIDU_NET_SERVER_STOP_UPLOAD = 'BAIDU_SERVER_STOP_UPLOAD'

# 百度网盘access_token
BAIDU_ACCESS_TOKEN = "baidu_net_access_token"

# master任务执行的平台
task_platform = "yingke"
# 清除缓存的标记
clean_cache_flag = "clean_cache"

# 监控 redis前缀
MONITOR_KEY_PREFIX = "monitor:"

# 设置6天过期时间
RECORD_LIVE_TIME_LIMIT = "_recorded_live:"

# 获取本机的公网IP
def get_external_ip():
    for i in range(5):
        try:
            ip = requests.get("https://myip.ipip.net/json").json().get('data').get("ip")
            # ip = requests.get("https://checkip.amazonaws.com").text.strip()
            return ip
        except Exception as ee:
            print(traceback.format_exc())
            time.sleep(2)


# 单台服务器最大录制限制 （主服务器为2)
LOCAL_IP = get_external_ip()
print("打印本机IP:", LOCAL_IP)
LIMIT_RECORD_IP = ['117.62.206.4', '49.65.101.22', '117.62.203.63', '49.65.102.211', '117.62.204.191']
if LOCAL_IP in LIMIT_RECORD_IP:

    MAX_RECORD_LIMIT = 1
else:
    MAX_RECORD_LIMIT = 2
screen_info = [(1280, 1024), (1920, 1080)]


# chromepath
if ONLINE:
    CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
else:
    CHROME_PATH = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"



# 表名
live_table = "live_multi"
live_record_table = "live_save_path_multi"

# 记录最大录屏个数
PLATFORM_MAX_LIVE = 600

# 获取当前队列人气最高直播间
remote_hot_living_max_value = f"http://{new_master_server_ip}:{port}/rs/getMaxValue"

# # 远程redis请求get数据url
# remote_redis_get = "http://127.0.0.1:5000/rs/getValue"
#
# # 远程redis请求set数据url
# remote_redis_set = "http://127.0.0.1:5000/rs/setValue"

# 远程redis请求百度网盘账号信息
# remote_redis_baidu_value = f"http://{new_master_server_ip}:{port}/rs/baiduValue"
remote_baidu_value = f"http://{new_master_server_ip}:{port}/baidu/accountvalue"


# 远程redis请求上报信息到监控服务
remote_redis_monitor_set = f"http://{new_master_server_ip}:{port}/rs/uploadMonitor"



# 更新直播表数据库操作
remote_mysql_update_live = f"http://{new_master_server_ip}:{port}/ml/updateLive"

# 保存直播记录表操作
remote_mysql_save_live_path = f"http://{new_master_server_ip}:{port}/ml/saveLivePath"

# 更新直播记录表操作
remote_mysql_update_live_path = f"http://{new_master_server_ip}:{port}/ml/updateLivePath"


# cookie相关， 获取cookie
remote_mysql_get_cookie = f"http://{new_master_server_ip}:{port}/cookie/getcookie"

# 保存cookie
remote_mysql_set_cookie = f"http://{new_master_server_ip}:{port}/cookie/setcookie"

# 修改cookie
remote_mysql_update_cookie = f"http://{new_master_server_ip}:{port}/cookie/updatecookie"

# 获取验证码
remote_get_sms_code = f"http://{new_master_server_ip}:{port}/sms/getcode"

# 获取用户账号名和密码
remote_get_user_info = f"http://{new_master_server_ip}:{port}/account/userinfo"

# 保存已经录制的直播间
remote_set_time_limit_recorded_room = f"http://{new_master_server_ip}:{port}/rs/settimelimitrecordroom"

# 检查该直播间是否已经录制
remote_check_time_limit_recorded_room = f"http://{new_master_server_ip}:{port}/rs/checktimelimitrecordroom"

# 录制状态和直播状态记录

LIVE_START = 1  # 直播开始
LIVE_END = 2  # 直播结束


RECORD_NOT_START = 0  # 录制未开始
RECORD_START = 1  # 录制开始
RECORD_END = 2  # 录制结束
RECORD_ERROR = 3  # 录制出现异常
RECORD_NEED_COOKIE = 4  # 录制登录异常
RECORD_FORCE_END = 5  # 录制异常，服务卡死，monitorServer推送强制结束
RECORD_ERROR_MAP = {
    lock_auth_error: 9,  # 录制不允许观看
    lock_page_error: 6  # 录制视频页面错误
}
RECORD_CYCLE_LIMIT = 7  # 录制限制，不进行录制
RECORD_REMOVE = 8

# 打码平台账号密码
captcha_account = "maxDevid"
captcha_password = "Ma123456"