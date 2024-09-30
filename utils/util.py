# -*- coding: utf-8 -*-
"""
@Time ： 2023/4/11 9:36
@Auth ： maqing
@File ：util.py
@IDE ：PyCharm
@Motto：ABC(Always Be Coding)
"""
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import uuid

import psutil
import pyautogui
import requests

sys.path.append(os.path.dirname(__file__))
import datetime
import traceback

from utils.CONSTANT import ROOT_PATH, SALT, LOCAL_IP, remote_redis_monitor_set
from utils.logConfig import log as logging

def createdir(platform, title):
    # 获取当前日期和时间
    now = datetime.datetime.now()

    # 根据当前日期和时间创建以年/月/日开头的文件夹名
    if not os.path.exists(os.path.join(ROOT_PATH, "static", "video")):
        os.mkdir(os.path.join(ROOT_PATH, "static", "video"))
    folder_name = os.path.join(ROOT_PATH, "static", "video", now.strftime("%Y\\%m\\%d"), platform + "_" + title)

    # 如果文件夹不存在，则创建
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)
        logging.info(f"文件夹 {folder_name} 创建成功！")
    else:
        logging.info(f"文件夹 {folder_name} 已经存在！")
    return folder_name


def clean_element(driver, eleMent):
    # 删除指定元素
    try:

        driver.execute_script("""
        var element = arguments[0];
        element.parentNode.removeChild(element);
        """, eleMent)
    except Exception as ee:
        logging.info(traceback.format_exc())


def getVideoList(record_time, videoPath):
    videoList = []
    # 访问 video 文件夹 (假设视频都放在这里面)
    for root, dirs, files in os.walk(videoPath):
        # 按文件名排序
        files.sort()
        # 遍历所有文件
        for file in files:
            # 如果后缀名为 .mp4
            if os.path.splitext(file)[1] in ['.webm', ".mp4"] and "first" not in file:
                # 拼接成完整路径
                filePath = os.path.join(root, file)
                # 获取创建时间
                create_time = os.path.getctime(filePath)
                # 只取本次录屏开始时候存的视频
                if create_time > record_time:
                    videoList.append(filePath)
    return videoList


def merge_video(videoList, output_mp4=None):
    '''使用ffmpeg拼接文件夹中的mp4视频
    :param mp4_dir: 存放mp4的文件夹
    :param output_mp4: 输出的mp4文件，若没有指定则使用文件夹的名字
    :return: None
    '''

    cmd = "ffmpeg -i "
    for index, video in enumerate(videoList):
        if index == 0:
            a = f'"concat:{video}|'
        elif index == len(videoList) -1:
            a = f'{video}"'
        else:
            a = f'{video}|'
        cmd += a

    cmd += f" -c copy {output_mp4}"
    logging.info(cmd)
    # os.system(cmd)
    if not os.path.exists(os.path.join(ROOT_PATH, "log")):
        os.mkdir(os.path.join(ROOT_PATH, "log"))

    # 存放ffmpeg 合并视频的日志
    stdout_path = os.path.join(os.path.join(ROOT_PATH, "log", "stdout.txt"))
    stderr_path = os.path.join(os.path.join(ROOT_PATH, "log", "stderr.txt"))
    with open(stdout_path, "wb") as out, open(stderr_path, "wb") as err:
        proc1 = subprocess.Popen(cmd, shell=True, stdout=out, stderr=err, bufsize=-1)
        proc1.wait()
        proc1.kill()

import subprocess

def is_vp8_or_h264(filename):
    cmd = f"ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of default=noprint_wrappers=1:nokey=1 {filename}"
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    codec_name = result.stdout.strip().lower()
    return codec_name


def cleanCacheVideo(file_path, downloadTime, deleteall=False):
    '''
    :param file_path 视频所在文件夹
    :param downloadTime: 任务创建时间
    :param deleteall: 是否删除该该文件夹下所有视频文件
    :return:
    '''
    if isinstance(downloadTime, int):
        int_downloadTime = downloadTime
    else:
        int_downloadTime = int(time.mktime(time.strptime(downloadTime, '%Y-%m-%d %H:%M:%S')))
    if not os.path.exists(file_path):
        logging.info(f"目标文件夹不存在:{file_path}")
        return None
    for file in os.listdir(file_path):
        # 拼接成完整路径
        filePath = os.path.join(file_path, file)
        print(filePath)
        if os.path.isfile(filePath):
            # 如果后缀名为 .mp4
            if os.path.splitext(file)[1] in ['.mp4', '.webm'] or ("first" in file):
                # 获取创建时间
                create_time = os.path.getctime(filePath)
                # 只取本次录屏开始时候存的视频
                if deleteall:
                    logging.info(f"正在删除{filePath}")
                    os.remove(filePath)
                else:
                    if create_time < int_downloadTime:
                        logging.info(f"正在删除{filePath}")
                        os.remove(filePath)


# 查询本机公网IP
def get_external_ip():
    try:
        ip = requests.get("http://ip.jsontest.com/").json().get('ip')
        return ip
    except:
        return None

def create_error_video(create_time, video_path, target_file_name):
    # 先转换为时间数组
    timeArray = time.strptime(create_time, "%Y-%m-%d %H:%M:%S")
    # 转换为时间戳
    create_time_int = int(time.mktime(timeArray))
    target_path = fr"{video_path}\target\{target_file_name}"
    videoList = getVideoList(create_time_int, video_path)
    merge_video(videoList, target_path)

def remove_special_chars(text):
    # 去除特殊字符和空格
    cleaned_text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]', '', text)
    return cleaned_text


# 给主服务请求通讯加密
def generate_sign(data):
    # 在服务器端也要使用相同的签名算法生成签名
    return hashlib.md5(data.encode('utf-8')).hexdigest()


def add_sign_to_request(view_func):
    def decorated_view(**kwargs):
        # 获取请求的data数据
        url = kwargs.get("url")
        data = kwargs.get("data")
        request_data = copy.deepcopy(data)
        request_data["time"] = int(time.time())
        json_data = json.dumps(request_data, separators=(',', ':'))

        # 计算sign
        sign = generate_sign(json_data + SALT)

        # 添加sign到请求headers中
        headers = kwargs.get('headers', {})
        headers['sign'] = sign
        if not headers.get("user-agent"):
            headers["user-agent"] = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36'
        if not headers.get("cookie"):
            headers["cookie"] = str(uuid.uuid4()).replace("-", "")
        kwargs['headers'] = headers
        kwargs['data'] = request_data

        # 调用原始的requests方法发送请求
        response = view_func(**kwargs)
        return response

    return decorated_view


@add_sign_to_request
def remote_request(url, data, headers=None):
    for i in range(3):
        try:
            response = requests.post(url=url, json=data, headers=headers)
            return response.json()
        except Exception as ee:
            logging.error(f"url:{url}--data:{data}--交互失败:{traceback.format_exc()}")
    return None


def get_chrome_pid(driver_pid):
    chrome_pid_list = []
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        if proc.info['cmdline']:
            if f"scoped_dir{driver_pid}_" in " ".join(proc.info['cmdline']):
                chrome_pid_list.append(proc.info['pid'])
    return chrome_pid_list


def kill_process_by_pid(pid):
    try:
        process = psutil.Process(pid)
        process.terminate()
        logging.info(f"Process with PID {pid} terminated successfully.")
        return True
    except psutil.NoSuchProcess:
        logging.info(f"Process with PID {pid} does not exist.")
    except psutil.AccessDenied:
        logging.info(f"Access denied. Couldn't terminate the process with PID {pid}.")
    except psutil.Error as e:
        logging.info(f"Error occurred while terminating the process with PID {pid}: {e}")
    return False


def get_service_info_by_pid(pid):
    try:
        process = psutil.Process(pid)
        service_info = process.as_dict(attrs=['pid', 'name', 'username', 'status', 'cmdline'])
        return service_info['pid'], service_info['name'], service_info['status']
    except psutil.NoSuchProcess:
        return None, None, None

import psutil

def get_disk_free_space(path):
    try:
        disk_info = psutil.disk_usage(path)
        free_space = disk_info.free
        if free_space is not None:
            free_space_g = free_space / (1024 * 1024 * 1024)
            return free_space_g
    except Exception as e:
        print(f"Error: {e}")
        return None



# 给服务端的监控模块上报状态
def upload_status(record_status, task, chrome_pid_list, chrome_driver_pid, server_pid, video_save_path):
    '''
    如果服务异常卡死需要杀死chrome/杀死服务/清除原来的录屏视频缓存
    :param record_status: 录制状态
    :param task: 录制任务Dict
    :param chrome_pid_list: 打开的chrome的pid列表
    :param chrome_driver_pid: 打开的chrome driver的pid
    :param server_pid: 多进程服务的pid
    :param video_save_path: 视频保存位置，
    :return:
    '''
    data = {
        "record_status": record_status,
        "upload_time": int(time.time()),
        "live_id": task.get("live_id"),
        "live_save_path_id": task.get("id"),
        "link": task.get("link"),
        "chrome_pid_list": chrome_pid_list,
        "chrome_driver_pid": chrome_driver_pid,
        "server_pid": server_pid,
        "video_save_path": video_save_path,
        "title": get_title(task),
        "platform": task.get("platform"),
        "ip": LOCAL_IP
    }

    upload_result = remote_request(url=remote_redis_monitor_set, data=data)
    logging.info(f"data:{data}上报结果为:{upload_result}")

def get_title(data):
    '''
    根据内容设置标题
    :param data:
    :return:
    '''
    title_str = ""
    nickname = data.get("nickname")
    title = data.get("title")
    room_id = data.get("room_id")
    user_name = data.get("userName")

    if room_id:
        title_str += room_id
    if user_name:
        title_str += f"_{user_name}"
    return title_str


def click_element(driver, element):
    driver.execute_script("arguments[0].click();", element)


# 截图保存路径
def create_img_save_path():
    img_path = os.path.join(ROOT_PATH, "error")
    if not os.path.exists(img_path):
        os.mkdir(img_path)
    return img_path

def cap_screen(file_name):
    # 保存文件路径
    base_dir_path = create_img_save_path()
    # 获取屏幕的大小
    screen_width, screen_height = pyautogui.size()
    # 捕捉整个屏幕的图像
    screenshot = pyautogui.screenshot()
    # 保存截图为文件
    save_file_path = os.path.join(base_dir_path, file_name)
    screenshot.save(save_file_path)
    return save_file_path

def click_positions(positions):
    # 点击多个坐标
    for pos in positions:
        pos = pos.split(",")
        pyautogui.moveTo(int(pos[0]),int(pos[1]), duration=0.5)
        pyautogui.click()
        time.sleep(0.2)
    logging.info('点击坐标完毕...')

def get_screen_size():
    # 获取当前屏幕的宽度和高度
    screen_width, screen_height = pyautogui.size()

    print(f"屏幕分辨率：宽 {screen_width}px x 高 {screen_height}px")
    return screen_width, screen_height


if __name__ == '__main__':
    # createdir("douyin", "张三")
    # L = []
    # cleanCacheVideo("2023-04-22 23:59:59", True)
    # 指定磁盘路径，例如：C:、D:、/、/mnt/data 等
    disk_path = "D:"

    free_space = get_disk_free_space(disk_path)

    print(f"剩余空间: {free_space:.2f} GB")
