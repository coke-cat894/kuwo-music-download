import requests
import pymysql
import time
from generateUUDI import generate_uuid_v1

db = pymysql.connect(
    # host='localhost',
    host='61.153.191.212',
    user='root',
    password='LYARC!@#',
    database='arc',
    charset='utf8mb4'
)
cursor = db.cursor()


remark = "欧美组合"

def check_exist(mid):
    sql = """
       select * from singer where singer_id = %s and platform = 'kuwo'
       """
    cursor.execute(sql, (mid))
    if cursor.fetchone():
        sql = """
        update singer set remark = '欧美组合' where singer_id = %s and platform = 'kuwo'
        """
        cursor.execute(sql, (mid))
        db.commit()
        print('更新成功...')
        return True
    else:
        return False




def process_item(item):
    if check_exist(item['singer_id']):
        print("%s--重复爬取，跳过保存.." % item['singer_id'])
    else:
        sql = """
           INSERT INTO singer(area_id,singer_id,singer_name,other_name,singer_pic,create_time,platform,page,status,remark)
           VALUES (%s, %s, %s, %s, %s,%s,%s,%s,%s, %s)
           """

        create_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        cursor.execute(sql, (
            item['area_id'] ,
            item['singer_id'],
            item['name'],
            item['other_name'],
            item['singer_pic'],
            create_time,
            'kuwo',
            item['page'],
            item['status'],
            remark
        ))
        db.commit()
        print('插入成功...')
    return item
def getSingers(page=1,size=60):
    """
    获取歌手列表
    :param page: 页码，从1开始
    :param size: 每页多少条数据
    category: 0-全部 1-华语男 2-华语女 3-话语组合 4-日韩男 5-日韩女 6-日韩组合 7-欧美男 8-欧美女 9-欧美组合
    :return:
    """
    req_id = generate_uuid_v1()
    url = f"https://wapi.kuwo.cn/api/www/artist/artistInfo?category=9&prefix=&pn={page}&rn={size}&httpsStatus=1&reqId={req_id}&plat=web_www&from="
    payload = {}
    headers = {
      'Accept': 'application/json, text/plain, */*',
      'Accept-Language': 'zh-CN,zh-TW;q=0.9,zh;q=0.8,en-US;q=0.7,en;q=0.6',
      'Cache-Control': 'no-cache',
      'Connection': 'keep-alive',
      'Origin': 'https://www.kuwo.cn',
      'Pragma': 'no-cache',
      'Referer': 'https://www.kuwo.cn/',
      'Sec-Fetch-Dest': 'empty',
      'Sec-Fetch-Mode': 'cors',
      'Sec-Fetch-Site': 'same-site',
      'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
      'sec-ch-ua': '"Google Chrome";v="125", "Chromium";v="125", "Not.A/Brand";v="24"',
      'sec-ch-ua-mobile': '?0',
      'sec-ch-ua-platform': '"Windows"'
    }
    try:
      response = requests.request("GET", url, headers=headers, data=payload)

      # print(response.text)
      return response.json()
    except Exception as e:
      print(e)

def save_one_page(data):
    singer_list = data.get('data', {}).get('artistList', [])
    if not singer_list:
        return
    for singer in singer_list:
        singer = {
            'area_id': '-1',
            'singer_id': singer.get('id'),
            'name': singer.get('name', ''),
            'other_name': singer.get('aartist', ''),
            'singer_pic': singer.get('pic', ''),
             'page': '1',
            'status': '0'
        }
        print(singer)
        process_item(singer)
if __name__ == '__main__':
    first_batch = getSingers()
    save_one_page(first_batch)
    total = first_batch['data']['total']
    pages = int(total) // 60 + 1
    print(f'共{total}位歌手，共{pages}页')
    for i in range(1, pages):
        one_batch = getSingers(i+1)
        save_one_page(one_batch)

