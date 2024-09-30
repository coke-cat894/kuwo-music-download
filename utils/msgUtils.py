# -*- coding: utf-8 -*-
"""
@Time ： 2023/4/18 11:25
@Auth ： maqing
@File ：msgUtils.py
@IDE ：PyCharm
@Motto：ABC(Always Be Coding)
"""
import json
import smtplib
import traceback
from email.header import Header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

import requests

from logConfig import log as logging


def sendEmail(title, content, receivers, file=None):
    sender = "maxma66@163.com"
    mail_host = "smtp.163.com"  # SMTP服务器
    mail_user = "maxma66@163.com"  # 用户名
    mail_pass = "RALLULXJGERJGFJU"  # 授权密码，非登录密码

    msg = MIMEMultipart()
    msg['From'] = "{}".format(sender)
    msg['To'] = ",".join(receivers)
    # 文字部分
    msg['Subject'] = title  # 主题
    strstr = content  # 文字内容
    att = MIMEText(strstr, 'plain', 'utf-8')
    msg.attach(att)
    # 附件
    if file:
        if not isinstance(file, list):
            att = MIMEApplication(open(file, 'rb').read())  # 你要发送的附件地址
            att.add_header('Content-Disposition', 'attachment', filename=file)  # filename可随意取名
            msg.attach(att)
        else:
            # 多附件发送
            for filepath in file:
                att = MIMEApplication(open(filepath, 'rb').read())  # 你要发送的附件地址
                att.add_header('Content-Disposition', 'attachment', filename=filepath)  # filename可随意取名
                msg.attach(att)

    try:
        smtpObj = smtplib.SMTP_SSL(mail_host, 465)  # 启用SSL发信, 端口一般是465
        smtpObj.login(mail_user, mail_pass)  # 登录验证
        smtpObj.sendmail(sender, receivers, msg.as_string())  # 发送
    except smtplib.SMTPException as e:
        logging.error(f"邮件发送失败e:{e}")


def wechat_warning_base(title, content, WEBHOOK_TOKEN):
    try:
        headers = {
            'Content-Type': 'application/json'
        }

        text = {}
        text['content'] = "{}\n{}".format(title, content)

        request_body = {'msgtype': 'text', 'text': text}
        payLoad = json.dumps(request_body)
        logging.info("发送企业微信报警信息---{}".format(WEBHOOK_TOKEN + payLoad))
        response = requests.request("POST", WEBHOOK_TOKEN, headers=headers, data=payLoad, timeout=1)
        content = response.text
        logging.info("发送企业微信报警信息结果——{}".format(content))
        return content
    except Exception as ee:
        logging.error(traceback.format_exc())
        return ''




if __name__ == '__main__':
    # print(sendEmail("test", |content=f"redis key value ，注意查看", receivers=["maqing@akkj8.onexmail.com"]))
    wechat_warning_base("test", content="msg test", WEBHOOK_TOKEN=WEBHOOK)