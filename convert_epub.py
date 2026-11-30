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
    convert_epub(src, dst, converter)
    print(f'{dst}转换成功。')


if __name__ == '__main__':
    main()
