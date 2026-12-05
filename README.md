## 安装相关 Python 库

```
pip install opencc
```

## 输出帮助

```
$ python convert_epub.py -h
usage: convert_epub.py [-h] [-f] [-m MODE] [--bmap FILE] [--amap FILE] [-o OUTPUT] [-l] [input]

epub 简繁转换工具

positional arguments:
  input                输入的 epub 文件

options:
  -h, --help           show this help message and exit
  -f, --force          若目标文件已存在，直接覆盖而不加时间戳(方便测试)
  -m, --mode MODE      转换模式，默认为繁体转简体(s2t)，可以通过 -l 参数查看所有的转换模式
  --bmap FILE          增加自定义的词典映射，在mode生效之前(目前支持.json和.txt格式，.txt格式的写法详见opencc项目中的字典格式)
  --amap FILE          增加自定义的词典映射，在mode生效之后(目前支持.json和.txt格式，.txt格式的写法详见opencc项目中的字典格式)
  -o, --output OUTPUT  输出文件路径(默认自动转换文件名)
  -l, --list           列出可以选择的模式
```

## 列出可以选择的模式

```
$ python convert_epub.py -l
s2t     简体到繁体
t2s     繁体到简体
s2tw    简体到台湾正体
tw2s    台湾正体到简体
s2hk    简体到香港繁体(香港小学学习字词表标准)
hk2s    香港繁体(香港小学学习字词表标准)到简体
s2twp   简体到繁体(台湾正体标准)并转换为台湾常用词汇
tw2sp   繁体(台湾正体标准)到简体并转换为中国大陆常用词汇
t2tw    繁体(OpenCC 标准)到台湾正体
t2hk    繁体(OpenCC 标准)到香港繁体(香港小学学习字词表标准)
t2jp    繁体(OpenCC 标准，旧字体)到日文新字体
jp2t    日文新字体到繁体(OpenCC 标准，旧字体)
hk2t    香港繁体(香港小学学习字词表标准)到繁体(OpenCC 标准)
tw2t    台湾正体到繁体(OpenCC 标准)
```

## 将书籍从繁体转换成简体

### 默认方式

```
$ python convert_epub.py xxx.epub
```

默认写法会将文件名 xxx.epub 同时通过你指定的模式转换成另一种形式，比如繁体变成简体，同时，带有下划线和时间戳。

### 指定模式

```
$ python convert_epub.py xxx.epub -m tw2s
```

### 指定输出文件名

```
$ python convert_epub.py xxx.epub -m tw2s -o XXX.epub
```

### 覆盖写入

自动转换成对应的文件名(不带时间戳)，然后多次运行的话会覆盖写入目标文件。

这种方式也方便调试，并且有时候这种输出也是我们所需要的。

```
$ python convert_epub.py xxx.epub -m tw2s -f
```

`-f` 这种模式，会默认使用对应的文件名，比如上面的 `tw2s` 这种模式的话，则会将 xxx.epub 转成简体，然后以对应的文件名覆盖写入到对应位置。不带时间戳！

### 单词映射
映射的单词集以每行两个词，中间加 `\t` 为基准。

#### mode 转换之前

```
$ python convert_epub.py xxx.epub --bmap bmap.txt
```

#### mode 转换之后

```
$ python convert_epub.py xxx.epub --amap amap.txt
```
