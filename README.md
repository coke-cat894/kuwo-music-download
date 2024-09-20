# 获取酷我所有歌手信息以及歌曲信息
# 1. 获取歌手信息(走的网页版接口)
文件夹QQMusicSingers为获取歌手信息的代码,在此文件夹下
执行```scrapy crawl getSingers```可以保存歌曲信息到数据库singer表中

# 2. 爬取歌手下的所有的歌曲信息
在文件夹QQMusicSongs下执行```scrapy crawl getSongs```保存歌曲信息到mongo数据库里

# 3. 歌词下载已经抓好包，可以保存为LRC格式文件，歌曲下载目前只能下载非付费歌曲