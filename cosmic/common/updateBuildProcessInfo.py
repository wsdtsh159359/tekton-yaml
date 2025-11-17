# -*- coding: UTF-8 -*-
from __future__ import unicode_literals
import json
import sys
import requests


class BuildProcess:
    buildNum = " "
    buildImageVersion = ""
    scriptUrl = ""
    scriptBranch = ""
    commitId = ""
    scriptCommitId = ""
    invokeType = ""


    def __init__(self,buildNum,buildImageVersion, scriptUrl, scriptBranch ,commitId, scriptCommitId, invokeType):
        self.buildNum=buildNum
        self.buildImageVersion=buildImageVersion
        self.scriptUrl = scriptUrl
        self.scriptBranch = scriptBranch
        self.commitId = commitId
        self.scriptCommitId = scriptCommitId
        self.invokeType = invokeType


def update_build_process(url, jsonStr):
    """
    更新构建过程信息
    :param url: 请求接口地址
    :param data: 请求体json内容
    :return:
    """
    print("开始发起请求")
    response = requests.post(url=url, json=jsonStr)
    return response.json()


if __name__ == '__main__':
    print("开始发送更新构建过程信息请求")
    run_id = sys.argv[1]
    print("run_id:"+run_id)
    task_id = sys.argv[2]
    print("task_id:"+task_id)
    state = sys.argv[3]
    print("state:"+state)
    build_num = sys.argv[4]
    print("build_num:"+build_num)
    build_image_version = sys.argv[5]
    print("build_image_version:"+build_image_version)
    scriptUrl = sys.argv[6]
    print("scriptUrl:"+scriptUrl)
    scriptBranch = sys.argv[7]
    print("scriptBranch:"+scriptBranch)
    commitId = sys.argv[8]
    print("commitId:"+commitId)
    scriptCommitId = sys.argv[9]
    print("scriptCommitId:"+scriptCommitId)
    invokeType = sys.argv[10]
    print("invokeType:"+invokeType)
    url = sys.argv[11]
    print("url:"+url)
    process = BuildProcess(build_num, build_image_version, scriptUrl, scriptBranch, commitId,scriptCommitId,invokeType)
    sonStr = json.dumps(process, default=lambda obj: obj.__dict__, sort_keys=True, indent=4, ensure_ascii=False)
    jsonLoad = json.loads(sonStr)
    print(jsonLoad)
    targetUrl = url+run_id+"/"+task_id+"/"+state
    print("请求地址:"+targetUrl)
    print(update_build_process(targetUrl, jsonLoad))
    print("请求完成")









