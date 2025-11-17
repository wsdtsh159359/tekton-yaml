# -*- coding: UTF-8 -*-
from __future__ import unicode_literals
import json
import sys
import requests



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



if __name__ == '__main__':
    runId = sys.argv[1]
    taskId = sys.argv[2]
    buildNum = sys.argv[3]
    url = sys.argv[4]
    appImageName = sys.argv[5]
    dmZipName = sys.argv[6]
    artifactList = []
    artifact = BuildArtifacts(appImageName, appImageName, "image", 0.00)
    dmArtifact = BuildArtifacts(dmZipName, " ", "dm", 0.00)
    if bool(appImageName):
       artifactList.append(artifact)
    if bool(dmZipName):
       artifactList.append(dmArtifact)
    artifactsInfo = BuildArtifactsInfo(artifactList)
    sonStr = json.dumps(artifactsInfo, default=lambda obj: obj.__dict__, sort_keys=True, indent=4, ensure_ascii=False)
    print("当前请求体内容:")
    print(sonStr)
    jsonLoad = json.loads(sonStr)
    targetUrl = url+runId+"/"+taskId
    print(update_build_Artifacts(targetUrl, jsonLoad))
