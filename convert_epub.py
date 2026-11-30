"""
opencc 预设文件：
(引自 https://zhuanfou.com/ask/79528324_1716)

s2t.json 简体到繁体
t2s.json 繁体到简体
s2tw.json 简体到台湾正体
tw2s.json 台湾正体到简体
s2hk.json 简体到香港繁体（香港小学学习字词表标准）
hk2s.json 香港繁体（香港小学学习字词表标准）到简体
s2twp.json 简体到繁体（台湾正体标准）并转换为台湾常用词汇
tw2sp.json 繁体（台湾正体标准）到简体并转换为中国大陆常用词汇
t2tw.json 繁体（OpenCC 标准）到台湾正体
t2hk.json 繁体（OpenCC 标准）到香港繁体（香港小学学习字词表标准）
t2jp.json 繁体（OpenCC 标准，旧字体）到日文新字体
jp2t.json 日文新字体到繁体（OpenCC 标准，旧字体）
hk2t.json 香港繁体（香港小学学习字词表标准）到繁体（OpenCC 标准）
tw2t.json 台湾正体到繁体（OpenCC 标准）
"""
import opencc
import time
import zipfile
import os


def get_timestamp():
    return time.strftime('%y%m%d%H%M%S')


file = '測試.epub'
converter = opencc.OpenCC('tw2s.json')
output = converter.convert(file)
if output in os.listdir():
    head, tail = output.rsplit('.', 1)
    output = f'{head}_{get_timestamp()}.{tail}'


def convert_epub(src, dst, converter: opencc.OpenCC):
    with (
        zipfile.ZipFile(src, "r") as rzf,
        zipfile.ZipFile(
            dst, "w",
            compression=zipfile.ZIP_DEFLATED
        ) as wzf,
    ):
        for info in rzf.infolist():
            print(info.filename)

            data = rzf.read(info.filename)
            if info.filename.endswith(('.xhtml', '.opf', '.ncx')):
                data = converter.convert(
                    data.decode('utf-8')
                ).encode('utf-8')

            wzf.writestr(info.filename, data)


convert_epub(file, output, converter)
