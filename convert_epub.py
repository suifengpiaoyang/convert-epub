"""
epub 简繁转化工具

opencc 预设文件：
(引自 https://zhuanfou.com/ask/79528324_1716)

注：模式在传到 opencc 里面，需要加 '.json'
"""
import opencc
import time
import zipfile
import os
import argparse
import re
import json


mode_map = {
    "s2t": "简体到繁体",
    "t2s": "繁体到简体",
    "s2tw": "简体到台湾正体",
    "tw2s": "台湾正体到简体",
    "s2hk": "简体到香港繁体(香港小学学习字词表标准)",
    "hk2s": "香港繁体(香港小学学习字词表标准)到简体",
    "s2twp": "简体到繁体(台湾正体标准)并转换为台湾常用词汇",
    "tw2sp": "繁体(台湾正体标准)到简体并转换为中国大陆常用词汇",
    "t2tw": "繁体(OpenCC 标准)到台湾正体",
    "t2hk": "繁体(OpenCC 标准)到香港繁体(香港小学学习字词表标准)",
    "t2jp": "繁体(OpenCC 标准，旧字体)到日文新字体",
    "jp2t": "日文新字体到繁体(OpenCC 标准，旧字体)",
    "hk2t": "香港繁体(香港小学学习字词表标准)到繁体(OpenCC 标准)",
    "tw2t": "台湾正体到繁体(OpenCC 标准)"
}

HELP_TEXT = ''
for key, value in mode_map.items():
    HELP_TEXT += f'{key}\t{value}\n'
HELP_TEXT = HELP_TEXT.strip()


def get_timestamp():
    return time.strftime('%y%m%d%H%M%S')


def get_pattern_from_map(words_map: None | dict):
    if words_map:
        # 按 key 长度降序排序，确保长词优先匹配(避免短词截断长词)
        key = sorted(words_map.keys(), key=len, reverse=True)
        pattern = re.compile('|'.join(key))
    else:
        pattern = None
    return pattern


def convert_epub(src, dst, converter: opencc.OpenCC, maps: None | dict = None):
    apattern = get_pattern_from_map(maps['amap'])
    bpattern = get_pattern_from_map(maps['bmap'])
    if bpattern:
        print('Before map enable')
    if apattern:
        print('After map enable.')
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
                # 在默认的转换器之前进行自定义转换
                data = data.decode('utf-8')
                if bpattern:
                    data = bpattern.sub(
                        lambda m: maps['bmap'][m.group(0)],
                        data
                    )
                data = converter.convert(data)
                if apattern:
                    data = apattern.sub(
                        lambda m: maps['amap'][m.group(0)],
                        data
                    )
                data = data.encode('utf-8')

            wzf.writestr(info.filename, data)


def read_map(file: str) -> dict:
    map_file = os.path.abspath(file).strip('"')
    if not os.path.exists(map_file):
        raise SystemExit(f'文件{map_file}不存在！')
    if map_file.endswith('.json'):
        with open(map_file, 'r', encoding='utf-8')as fl:
            custom_map = json.load(fl)
    elif map_file.endswith('.txt'):
        custom_map = {}
        with open(map_file, 'r', encoding='utf-8-sig')as fl:
            for each in fl:
                each = each.strip()
                if not each or each.startswith('#'):
                    continue
                key, value = each.split('\t')
                if ' ' in value.strip():
                    value = value.split(' ')[0]
                custom_map[key] = value
    else:
        raise SystemExit('--map 参数当前只支持 .txt 和 .json 文件！')
    return custom_map


def main():
    parser = argparse.ArgumentParser(
        description='epub 简繁转换工具'
    )

    parser.add_argument(
        'input',
        nargs='?',
        help='输入的 epub 文件'
    )
    parser.add_argument(
        '-f', '--force',
        action='store_true',
        help='若目标文件已存在，直接覆盖而不加时间戳(方便测试)'
    )
    parser.add_argument(
        '-m', '--mode',
        default='s2t',
        help='转换模式，默认为繁体转简体(s2t)，' +
        '可以通过 -l 参数查看所有的转换模式'
    )
    parser.add_argument(
        '--bmap',
        metavar='FILE',
        help='增加自定义的词典映射，在mode生效之前' +
        '(目前支持.json和.txt格式，.txt格式格式类似：words1\\twords2)'
    )
    parser.add_argument(
        '--amap',
        metavar='FILE',
        help='增加自定义的词典映射，在mode生效之后' +
        '(目前支持.json和.txt格式，.txt格式格式类似：words1\\twords2)'
    )
    parser.add_argument(
        '-o', '--output',
        help='输出文件路径(默认自动转换文件名)'
    )
    parser.add_argument(
        '-l', '--list',
        action='store_true',
        help='列出可以选择的模式'
    )

    args = parser.parse_args()

    if args.list:
        print(HELP_TEXT)
        return
    if not args.input:
        raise SystemExit('必须填写输入文件。')

    src = args.input.strip('"')
    src = os.path.abspath(src)

    if not src.endswith('.epub'):
        raise SystemExit('只接受.epub格式的文件！')
    if not os.path.exists(src):
        raise SystemExit(f'输入文件不存在：{src}')
    if args.mode not in mode_map:
        raise SystemExit(
            f'输入模式必须为这些模式的其中之一！\n{HELP_TEXT}'
        )
    maps = {
        'amap': None,
        'bmap': None
    }
    if args.amap:
        maps['amap'] = read_map(args.amap)
    else:
        maps['amap'] = None
    if args.bmap:
        maps['bmap'] = read_map(args.bmap)
    else:
        maps['bmap'] = None

    converter = opencc.OpenCC(args.mode + '.json')
    input_filename = os.path.basename(src)
    output_dir = os.path.dirname(src)
    if args.output:
        output_filename = args.output
    else:
        output_filename = converter.convert(input_filename)

    if not args.force:
        head, tail = output_filename.rsplit('.', 1)
        output_filename = f'{head}_{get_timestamp()}.{tail}'

    dst = os.path.join(output_dir, output_filename)
    print(f'正在转换{input_filename}...')
    convert_epub(src, dst, converter, maps)
    print(f'{dst}转换成功。')


if __name__ == '__main__':
    main()
