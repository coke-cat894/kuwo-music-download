# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class songItem(scrapy.Item):
    mid = scrapy.Field()
    song_name = scrapy.Field()
    singer_name = scrapy.Field()
    album_name = scrapy.Field()
    publish_time = scrapy.Field()
    is_vip = scrapy.Field()
    music_index_7 = scrapy.Field()
    music_index_30 = scrapy.Field()
    company = scrapy.Field()
    remark = scrapy.Field()
    tag = scrapy.Field()
    create_time = scrapy.Field()
    song_link = scrapy.Field()
    cover = scrapy.Field()
