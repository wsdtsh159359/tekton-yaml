# -*- coding: UTF-8 -*-
from __future__ import unicode_literals
import json
import sys
import requests
import os
import math


class BuildResult:
    runId = ""
    taskId = ""
    state = ""
    triggerName = ""
    scmUrl = ""
    branchName = ""
    artifactoryUrl = ""
    currentDayLogUrl = ""
    phone = ""
    codeSourceUrl = ""
    unittestSourceUrl = ""
    commitDate = 0
    email = ""
    authorName = ""
    taskName = ""
    failType = ""
    reason = ""

    def __init__(self,runId, taskId, state ,triggerName, scmUrl, branchName, artifactoryUrl, currentDayLogUrl, phone,codeSourceUrl, unittestSourceUrl, commitDate, email, authorName,taskName,failType,reason):
        self.runId = runId
        self.taskId = taskId
        self.state = state
        self.triggerName = triggerName
        self.scmUrl = scmUrl
        self.branchName = branchName
        self.artifactoryUrl = artifactoryUrl
        self.currentDayLogUrl = currentDayLogUrl
        self.phone = phone
        self.codeSourceUrl = codeSourceUrl
        self.unittestSourceUrl = unittestSourceUrl
        self.commitDate = commitDate
        self.email = email
        self.authorName = authorName
        self.taskName = taskName
        self.failType = failType
        self.reason = reason



def update_build_result(url, jsonStr):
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
    state = sys.argv[3]
    triggerName = sys.argv[4]
    scmUrl = sys.argv[5]
    branchName = sys.argv[6]
    currentDayLogUrl = sys.argv[7]
    phone = sys.argv[8]
    artifactoryUrl = sys.argv[9]
    codeSourceUrl = sys.argv[10]
    print("codeSourceUrl:"+codeSourceUrl)
    unittestSourceUrl = sys.argv[11]
    print("unittestSourceUrl:"+unittestSourceUrl)
    commitDate = sys.argv[12]
    print("commitDate:"+commitDate)
    email = sys.argv[13]
    print("email:"+email)
    authorName = sys.argv[14]
    taskName = sys.argv[15]
    failType = sys.argv[16]
    reason = sys.argv[17]
    url = sys.argv[18]
    print("authorName:"+authorName)
    result = BuildResult(runId, taskId, state, triggerName, scmUrl, branchName, artifactoryUrl, currentDayLogUrl, phone,codeSourceUrl,unittestSourceUrl,commitDate,email,authorName,taskName,failType,reason)
    sonStr = json.dumps(result, default=lambda obj: obj.__dict__, sort_keys=True, indent=4, ensure_ascii=False)
    print("当前请求体内容:")
    print(sonStr)
    jsonLoad = json.loads(sonStr)
    targetUrl = url+runId+"/"+taskId+"/"+state
    print("当前地址:"+targetUrl)
    # url = "http://172.19.108.224:8991/build-metadata/cosmic/record/update/result/"+runId+"/"+taskId+"/"+state
    print(update_build_result(targetUrl, jsonLoad))
