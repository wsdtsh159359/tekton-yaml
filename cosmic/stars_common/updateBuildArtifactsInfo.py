# -*- coding: UTF-8 -*-
from __future__ import unicode_literals
import json
import sys
import requests
import os
import math


class BuildArtifactsInfo:
    artifactList = []
    def __init__(self, artifactList):
        self.artifactList = artifactList



class BuildArtifacts:
    name = ""
    url = ""
    type = ""
    size = 0.00

    def __init__(self, name, url, type, size):
        self.name = name
        self.url = url
        self.type = type
        self.size = size


def update_build_Artifacts(url, jsonStr):
    """
    更新构建过程信息
    :param url: 请求接口地址
    :param data: 请求体json内容
    :return:
    """
    response = requests.post(url=url, json=jsonStr)
    return response



# 获取文件大小
def getFilrSize(path):
    try:
        size = os.path.getsize(path)
        return formatSize(size)
    except Exception as err:
        print(err)


# 获取文件夹大小
def getDirSize(path):
    sumsize = 0
    try:
        filename = os.walk(path)
        for root, dirs, files in filename:
            for fle in files:
                size = os.path.getsize(path + fle)
                sumsize += size
        return formatSize(sumsize)
    except Exception as err:
        print(err)


def formatSize(bytes):
        try:
            bytes = float(bytes)
            kb = bytes / 1024
        except:
             print("传入的字节格式不对")
             return "Error"
        if kb >= 1024:
            M = kb / 1024
            if M >= 1024:
                G = M / 1024
                return str(round((G,2)))+"G"
            else:
                return str(round(M,2))+"M"
        else:
            return str(round(kb,2))+"kb"



def get_artifacts(path,artifactUrl):
    print("当前制品路径:"+path)
    paths = os.walk(path)
    artifacts = []
    for path, dir_lst, file_lst in paths:
        for dir_name in dir_lst:
            chird_dir = os.path.join(path, dir_name)
            print("当前子路径:"+chird_dir)
            get_artifacts_details(chird_dir, artifactUrl,artifacts)
    return artifacts


def get_artifacts_details(path, artifactUrl, artifacts):
    paths = os.walk(path)
    for path, dir_lst, file_lst in paths:
        for file_name in file_lst:
            if "app" in path:
                type="jar"
                dir = "java"
            elif "dm" in path:
                type="dm"
                dir = "datamodel"
            elif "resource" in path:
                type = "resource"
                dir = "resource"
            else:
                type = "jar"
                dir = "java"
            if file_name.endswith(".zip") and file_name != "log.zip":
                url = artifactUrl+"/"+dir+"/"+file_name
                file_path = os.path.join(path, file_name)
                size=getFilrSize(file_path)
                build_result = BuildArtifacts(file_name, url, type, size)
                artifacts.append(build_result)
            else:
                continue
    return artifacts


if __name__ == '__main__':
    runId = sys.argv[1]
    taskId = sys.argv[2]
    buildNum = sys.argv[3]
    local_artifacts_path = sys.argv[4]
    artifactoryUrl = sys.argv[5]
    print("当前制品地址："+artifactoryUrl)
    url = sys.argv[6]
    print("当前请求url地址："+url)
    artifactList = get_artifacts(local_artifacts_path,artifactoryUrl)
    artifactsInfo = BuildArtifactsInfo(artifactList)
    sonStr = json.dumps(artifactsInfo, default=lambda obj: obj.__dict__, sort_keys=True, indent=4, ensure_ascii=False)
    print("当前请求体内容:")
    print(sonStr)
    jsonLoad = json.loads(sonStr)
    targetUrl = url+runId+"/"+taskId
    print(update_build_Artifacts(targetUrl, jsonLoad))
