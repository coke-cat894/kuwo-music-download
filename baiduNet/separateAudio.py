# -*- coding: utf-8 -*-
"""
从视频中剥离出音频保存到百度云服务中
"""
import os
import subprocess
import traceback

from utils.logConfig import log_baidu as logger

def separate_audio_from_video(video_path, audio_output_directory='audios'):
    # D:\workcode\arc\videoRecord\static\video\2024\08\19\douyu_9353924\target\douyu_9353924_20240819012000.webm
    logger.info(f'开始分离音频文件：{video_path}')
    try:
        base_video_path = os.path.dirname(video_path)
        audio_output_directory = os.path.join(base_video_path, audio_output_directory)
        if not os.path.exists(audio_output_directory):
            os.makedirs(audio_output_directory)
        base_filename = os.path.splitext(os.path.basename(video_path))[0]
        output_path = os.path.join(audio_output_directory, f'{base_filename}.mp3')

        command = f"ffmpeg -i \"{video_path}\" -q:a 0 -map a \"{output_path}\" -y"
        subprocess.run(command, shell=True, check=True)
        logger.info(f'分离音频文件完成：{video_path}')
        return output_path
    except Exception as ee:
        logger.error(traceback.format_exc())

