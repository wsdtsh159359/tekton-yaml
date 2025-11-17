#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author:高伟

import shutil
import sys
import json
import os
from glob import glob


def copy_file(srcfile, dstpath):                       # 移动函数
    if not os.path.isfile(srcfile):
        print ("%s not exist!"%(srcfile))
    else:
        fpath,fname=os.path.split(srcfile)             # 分离文件名和路径
        if not os.path.exists(dstpath):
            os.makedirs(dstpath)                       # 创建路径
        shutil.copy(srcfile, dstpath + fname)          # 移动文件
        print("copy %s -> %s"%(srcfile, dstpath + fname))


if __name__ == '__main__':
    json_path = sys.argv[1]
    src_dir = sys.argv[2]
    dst_dir = sys.argv[3]
    with open(json_path, 'r') as fp:
        json_data = json.load(fp)
        jarList = json_data['hotswap']
        for jar in jarList:
            src_file_list = glob(src_dir + jar+'-[0-9]*')  # glob获得路径下所有文件，可根据需要修改
            print(src_file_list)
            for srcfile in src_file_list:
                copy_file(srcfile, dst_dir)
