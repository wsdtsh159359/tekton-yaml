# -*- coding: UTF-8 -*-
from __future__ import unicode_literals
import json
import sys
import requests
import os
import math


class CallBackDepositoryInfos:
    url=""
    branch=""
    commitId=""
    def __init__(self,url,branch,commitId):
       self.url=url
       self.branch=branch
       self.commitId=commitId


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
    artifacts = []
    codeSourceUrl = ""
    unittestSourceUrl = ""
    commitId = ""
    commitDate = 0
    email = ""
    authorName = ""
    callBackDepositoryInfosList = []
    invokeType = ""
    taskName = ""
    failType = ""
    reason = ""
    isSuccessSend = True

    def __init__(self,runId, taskId, state ,triggerName, scmUrl, branchName, artifactoryUrl, currentDayLogUrl, phone, artifacts,codeSourceUrl, unittestSourceUrl,commitId, commitDate, email, authorName,callBackDepositoryInfosList,invokeType,taskName,failType,reason,isSuccessSend):
        self.runId = runId
        self.taskId = taskId
        self.state = state
        self.triggerName = triggerName
        self.scmUrl = scmUrl
        self.branchName = branchName
        self.artifactoryUrl = artifactoryUrl
        self.currentDayLogUrl = currentDayLogUrl
        self.phone = phone
        self.artifacts = artifacts
        self.codeSourceUrl = codeSourceUrl
        self.unittestSourceUrl = unittestSourceUrl
        self.commitId = commitId
        self.commitDate = commitDate
        self.email = email
        self.authorName = authorName
        self.callBackDepositoryInfosList = callBackDepositoryInfosList
        self.invokeType = invokeType
        self.taskName = taskName
        self.failType = failType
        self.reason = reason
        self.isSuccessSend = isSuccessSend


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


def update_build_result(url, jsonStr):
    """
    更新构建过程信息
    :param url: 请求接口地址
    :param data: 请求体json内容
    :return:
    """
    response = requests.post(url=url, json=jsonStr)
    return response






# 获取文件大小
def getFileSize(path):
    try:
        size = os.path.getsize(path)
        return formatSize(size)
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




def get_artifacts_details(path, artifactUrl):
    paths = os.walk(path)
    build_result={}
    for path, dir_lst, file_lst in paths:
        for file_name in file_lst:
            type="jar"
            dir = "java"
            if file_name.endswith(".zip"):
                url = artifactUrl+"/"+dir+"/"+file_name
                print(url)
                file_path = os.path.join(path, file_name)
                size = getFileSize(file_path)
                print(size)
                build_result = BuildArtifacts(file_name, url, type, size)
            else:
                continue
    print(build_result)
    return build_result

def getDepositoryInfosList(appNames):
    depositoryInfosList = []
    for app in appNames:
        jsonPath = app+".json"
        with open(jsonPath, 'r') as load_f:
            load_dict = json.load(load_f)
            depositoryInfosList.append(load_dict)
    return  depositoryInfosList

if __name__ == '__main__':
    runId = sys.argv[1]
    taskId = sys.argv[2]
    state = sys.argv[3]
    triggerName = sys.argv[4]
    branchName = sys.argv[5]
    artifactoryUrl = sys.argv[6]
    currentDayLogUrl = sys.argv[7]
    phone = sys.argv[8]
    local_artifacts_path = sys.argv[9]
    print("本地制品路径"+local_artifacts_path)
    invokeType = sys.argv[10]
    taskName = sys.argv[11]
    failType = sys.argv[12]
    reason = sys.argv[13]
    if state=="3":
       isSuccessSend = False
    else:
       isSuccessSend = True
    artifact = get_artifacts_details(local_artifacts_path,artifactoryUrl)
    artifacts = []
    artifacts.append(artifact)
    #appNames={"imsc","ai","bd","bsc","data","drp","fi","hr","imc","macc","mmc","occ","scm","scmc","ssc","taxc","tmc"}
    appNames={"imsc","bd","bsc","data","drp","fi","hr","imc","macc","mmc","occ","scm","scmc","ssc","taxc","tmc"}
    callBackDepositoryInfosList = getDepositoryInfosList(appNames)
    scmUrl="公共应用:biz-bos-ext"
    result = BuildResult(runId, taskId, state, triggerName, scmUrl,branchName, artifactoryUrl, currentDayLogUrl, phone, artifacts,"","","","","","",callBackDepositoryInfosList,invokeType,taskName,failType,reason,isSuccessSend)
    sonStr = json.dumps(result, default=lambda obj: obj.__dict__, sort_keys=True, indent=4, ensure_ascii=False)
    print("当前请求体内容:")
    print(sonStr)
    jsonLoad = json.loads(sonStr)
    url = "http://172.19.108.224:8991/build-metadata/cosmic/record/update/result/"+runId+"/"+taskId+"/"+state
    # url = "http://build-metadata-svc.cicd.svc.cluster.local:8991/build-metadata/cosmic/record/update/result/"+runId+"/"+taskId+"/"+state
    print(update_build_result(url, jsonLoad))