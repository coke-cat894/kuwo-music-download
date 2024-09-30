# -*- coding: utf-8 -*-
import logging
import os
import time
from concurrent_log_handler import ConcurrentRotatingFileHandler

from utils.CONSTANT import ROOT_PATH


class Logger(object):
    level_relations = {
        'debug':logging.DEBUG,
        'info':logging.INFO,
        'warning':logging.WARNING,
        'error':logging.ERROR,
        'crit':logging.CRITICAL
    }#日志级别关系映射

    def __init__(self,filename,level='info',when='D',backCount=3,fmt='%(asctime)s - %(pathname)s[line:%(lineno)d] - %(levelname)s: %(message)s'):
        self.logger = logging.getLogger(filename)
        format_str = logging.Formatter(fmt)#设置日志格式
        self.logger.setLevel(self.level_relations.get(level))#设置日志级别
        sh = logging.StreamHandler()#往屏幕上输出
        sh.setFormatter(format_str) #设置屏幕上显示的格式
        # th = handlers.TimedRotatingFileHandler(filename=filename,when=when,backupCount=backCount,encoding='utf8')#往文件里写入#指定间隔时间自动生成文件的处理器
        th = ConcurrentRotatingFileHandler(filename, mode='a', maxBytes=200*1024*1024, backupCount=backCount, encoding='utf8')#往文件里写入
        #实例化TimedRotatingFileHandler
        #interval是时间间隔，backupCount是备份文件的个数，如果超过这个个数，就会自动删除，when是间隔的时间单位，单位有以下几种：
        # S 秒
        # M 分
        # H 小时、
        # D 天、
        # W 每星期（interval==0时代表星期一）
        # midnight 每天凌晨
        th.setFormatter(format_str)#设置文件里写入的格式
        # 很重要，如果小于2再添加，否则调用一次会添加一次，导致越来越多
        if len(self.logger.handlers) < 2:
            self.logger.addHandler(sh) #把对象加到logger里
            self.logger.addHandler(th)


log_path = os.path.join(ROOT_PATH, "log")
if not os.path.exists(log_path):
    os.mkdir(log_path)

log = Logger(os.path.join(log_path, '{}.info'.format(time.strftime('%Y-%m-%d', time.localtime(time.time())))), level='info').logger
log_baidu = Logger(os.path.join(log_path, '{}.info'.format(time.strftime('baidu_%Y-%m-%d', time.localtime(time.time())))), level='info').logger
#pywin32-223:

if __name__ == '__main__':
    log.warning('警告')

#     log = Logger('all.alogg',level='debug')
#     log.logger.debug('debug')
#     log.logger.info('info')
#     log.logger.warning('警告')
#     log.logger.error('报错')
#     log.logger.critical('严重')
#     Logger('error.alogg', level='error').logger.error('error')