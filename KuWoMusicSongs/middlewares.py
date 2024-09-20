# Define here the models for your spider middleware
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/spider-middleware.html
import json
import random
import redis
import requests
from scrapy import signals

# useful for handling different item types with a single interface
from itemadapter import is_item, ItemAdapter
from scrapy.downloadermiddlewares.useragent import UserAgentMiddleware
import logging
logger = logging.getLogger(__name__)

# 设置随机请求头
class RandomUserAgentMiddleware(UserAgentMiddleware):
    def __init__(self, user_agent=''):
        super(RandomUserAgentMiddleware, self).__init__(user_agent)
        self.headers = {
            #   'Host': 'u.y.qq.com',
            #   'Accept': 'application/json',
            #   'Origin': 'https://y.qq.com',
              'User-Agent': '',
            #   'Content-Type': 'application/json; charset=UTF-8',
            #   'Referer': 'https://y.qq.com/wk_v17/',
              'Accept-Encoding': 'gzip, deflate',
              'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.6,en;q=0.5;q=0.4'
            }
        self.user_agent_list = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36',
            'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36',
            'Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36',
            'Mozilla/5.0 (Windows NT 6.3; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36',
            'Mozilla/5.0 (Windows NT 6.3; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36',
            'Mozilla/5.0 (Windows NT 6.2; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36',
            'Mozilla/5.0 (Windows NT 6.2; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36',
            'Mozilla/5.0 (Windows NT 6.4; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36',
            'Mozilla/5.0 (Windows NT 6.4; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36',
            'Mozilla/5.0 (Windows NT 6.1; Win64; x64; rv:54.0) Gecko/20100101 Firefox/54.0',
            'Mozilla/5.0 (Windows NT 6.1; Win64; x64; rv:55.0) Gecko/20100101 Firefox/55.0',
            'Mozilla/5.0 (Windows NT 6.1; WOW64; rv:54.0) Gecko/20100101 Firefox/54.0',
            'Mozilla/5.0 (Windows NT 6.1; WOW64; rv:55.0) Gecko/20100101 Firefox/55.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:54.0) Gecko/20100101 Firefox/54.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:55.0) Gecko/20100101 Firefox/55.0',
            'Mozilla/5.0 (Windows NT 10.0; WOW64; rv:54.0) Gecko/20100101 Firefox/54.0',
            'Mozilla/5.0 (Windows NT 10.0; WOW64; rv:55.0) Gecko/20100101 Firefox/55.0',
            'Mozilla/5.0 (Windows NT 6.2; Win64; x64; rv:54.0) Gecko/20100101 Firefox/54.0',
            'Mozilla/5.0 (Windows NT 6.2; WOW64; rv:54.0) Gecko/20100101 Firefox/54.0',
            'Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/53.0.47.134 Safari/537.36 QBCore/3.53.47.400 QQBrowser/9.0.2524.400 pcqqmusic/19.51.2259.0830 SkinId/10001|1ecc94|0|1|||1fd4af'
        ]
    def process_request(self, request, spider):
        if 'GetPlayTopIndexChart' not in request.url:
            logger.info("add user-agent")
            ua = random.choice(self.user_agent_list)
            if ua:
                self.headers['User-Agent'] = ua
                request.headers.update(self.headers)
        return None # 如果返回为None，意味着将request继续传递给权重低的中间件，如果不为None，将不会传递给其他中间件


# 配置代理ip

class QqmusicsongsProxyMiddleware:
    def __init__(self, host, port, password):
        self.host = host
        self.port = port
        self.password = password

        self.Pool = redis.ConnectionPool(host=self.host, password=self.password, port=self.port, max_connections=10)

        # proxy_ip = self.init_proxy()
        # logger.info(f'proxy ip is ---------->{proxy_ip}')

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            host = crawler.settings.get('REDIS_HOST'),
            port = crawler.settings.get('REDIS_PORT'),
            password = crawler.settings.get('REDIS_PASSWORD'),
        )

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)


    def init_proxy(self):

        conn = redis.Redis(connection_pool=self.Pool, decode_responses=True)

        proxy_ip = self.get_random_ip_from_list(conn)

        if not proxy_ip:
            logger.info(f"redis没有Ip, 代理商获取..")
            ip_list = self.get_proxy()
            logger.info(f"获取成功{proxy_ip}")
            for ip in ip_list:
                conn.lpush('scrapy_ip', json.dumps(ip))
            conn.expire('scrapy_ip', 60)

            proxy_ip = random.choice(ip_list)
            proxy_ip = json.dumps(proxy_ip)

        else:
            logger.info('redis有Ip')

        proxy_ip = json.loads(proxy_ip)
        return proxy_ip

    def get_random_ip_from_list(self,conn):
        # 获取列表的长度
        length = conn.llen('scrapy_ip')
        if length > 0:
            # 生成一个随机索引
            index = random.randint(0, length - 1)
            # 获取随机索引位置的元素
            element = conn.lindex('scrapy_ip', index)
            return element
        else:
            return None

    def get_proxy(self):
        ipUrl = "https://service.ipzan.com/core-extract?num=1&no=20221031062483127925&minute=3&format=json&repeat=1&pool=ordinary&mode=auth&secret=cuu86rlq1fsh6og"
        for i in range(3):
            ip_list = []
            response = requests.get(ipUrl, timeout=15).json()
            try:
                ipList = response.get("data", {}).get("list", [])
                for ipInfo in ipList:
                    ip = ipInfo.get("ip")
                    port = ipInfo.get("port")
                    account = ipInfo.get("account")
                    password = ipInfo.get("password")
                    expired = ipInfo.get("expired")
                    proxy = {
                        "http": f"http://{account}:{password}@{ip}:{port}",
                        "https": f"https://{account}:{password}@{ip}:{port}"
                    }
                    ip_list.append(proxy)
                return ip_list
            except Exception as ee:
                print(ee)




    def check_proxy(self,proxy):
        try:
            # http://myip.ipip.net/
            result = requests.get("http://myip.ipip.net", proxies=proxy, timeout=8)
            if result.status_code == 200:
                return True
            else:
                logger.info(f"代理检查返回结果:{result.status_code}-{result.text}")
                return False
        except Exception as ee:
            return False

    def get_proxy_from_api(self):
        for i in range(0,3):
            try:
                # proxy_ip = requests.get("http://127.0.0.1:8001/get_proxy", timeout=8).json()
                proxy_ip = requests.get("http://61.153.191.212:8001/get_proxy", timeout=8).json()
                if not proxy_ip:
                    logger.info(f"获取代理失败...")
                else:
                    logger.info(f"获取代理成功...")
                    return proxy_ip
            except Exception as ee:
                logger.info(f"获取代理失败...")
        return None

    def process_request(self, request, spider):
        # Called for each request that goes through the downloader
        # middleware.
        # proxy_ip = self.init_proxy()
        proxy_ip = self.get_proxy_from_api()
        logger.info(f'add proxy to request ---------->{proxy_ip}')
        request.meta['proxy'] = proxy_ip['http']
        # Must either:
        # - return None: continue processing this request
        # - or return a Response object
        # - or return a Request object
        # - or raise IgnoreRequest: process_exception() methods of
        #   installed downloader middleware will be called
        return None

    def process_response(self, request, response, spider):
        # Called with the response returned from the downloader.

        if response.status != 200:
            logger.info(f"-----请求状态码不为200重新请求----{response.status}")
            logger.info(request.url)
            request.dont_filter = True  # 重新发送的请求对象能够再次进入队列
            return request
        # Must either;
        # - return a Response object
        # - return a Request object
        # - or raise IgnoreRequest
        return response

    def process_exception(self, request, exception, spider):
        # Called when a download handler or a process_request()
        # (from other downloader middleware) raises an exception.

        # Must either:
        # - return None: continue processing this exception
        # - return a Response object: stops process_exception() chain
        # - return a Request object: stops process_exception() chain
        pass

