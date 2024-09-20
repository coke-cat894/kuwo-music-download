# 获取港台内地歌手信息以及歌曲信息
# 1. 获取歌手信息
文件夹QQMusicSingers为获取歌手信息的代码,在此文件夹下
执行```scrapy crawl getSingers```可以保存歌曲信息到数据库singer表中

# 2. 爬取歌手下的所有的歌曲信息
在文件夹QQMusicSongs下执行```scrapy crawl getSongs```保存歌曲信息到mongo数据库里
