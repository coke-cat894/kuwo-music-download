import requests

# musicId 是歌曲ID



#获取歌曲下载链接
url = "https://www.kuwo.cn/api/v1/www/music/playUrl?mid=72742818&type=music&httpsStatus=1&reqId=4584d710-76fa-11ef-9e1b-810ac698961b&plat=web_www&from="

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

response = requests.request("GET", url, headers=headers, data=payload)

print(response.text)
