import json

import requests


# musicId 是歌曲ID
#获取歌曲歌词
url = "https://www.kuwo.cn/openapi/v1/www/lyric/getlyric?musicId=167906908&httpsStatus=1&reqId=754c1020-7638-11ef-aec5-87e5516a8fa4&plat=web_www&from="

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

response = requests.request("GET", url, headers=headers, data=payload)

print(response.text)
# 解析JSON数据
data = json.loads(response.text)


# 提取歌词信息
lrclist = data.get('data', {}).get('lrclist', [])
if lrclist:
    # 创建并打开一个 lrc 文件
    with open('lyrics.lrc', 'w', encoding='utf-8') as lrc_file:
        for item in lrclist:
            line_lyric = item['lineLyric']
            time = item['time']
            min_sec = int(float(time))  # 获取时间的分钟和秒
            ms = int(float(time) * 1000) % 1000  # 获取毫秒部分
            lrc_file.write(f"[{min_sec // 60:02d}:{min_sec % 60:02d}.{ms:03d}]{line_lyric}\n")

    print("歌词文件已成功保存为 lyrics.lrc")