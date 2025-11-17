# -*- coding: UTF-8 -*-
from __future__ import unicode_literals
import json
import sys
import requests


class BuildInfo:
    scmUrl = " "
    scmType = ""
    domainName = ""
    cloudName = ""
    appName = ""
    branchName = ""
    operator = ""
    commitId = ""
    buildId = ""

    def __init__(self,scmUrl,scmType, domainName, cloudName , appName,branchName,operator,commitId,buildId):
        self.scmUrl=scmUrl
        self.scmType=scmType
        self.domainName = domainName
        self.cloudName = cloudName
        self.appName = appName
        self.branchName = branchName
        self.operator = operator
        self.commitId = commitId
        self.buildId = buildId


def send_post_request(url, jsonStr):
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
    print("开始发送请求多语言硬编码服务")
    scmUrl = sys.argv[1]
    scmType = sys.argv[2]
    domainName = sys.argv[3]
    cloudName = sys.argv[4]
    appName = sys.argv[5]
    branchName = sys.argv[6]
    operator = sys.argv[7]
    commitId = sys.argv[8]
    buildId = sys.argv[8]
    buildInfo = BuildInfo(scmUrl, scmType, domainName,cloudName,appName, branchName,operator,commitId,buildId)
    sonStr = json.dumps(buildInfo, default=lambda obj: obj.__dict__, sort_keys=True, indent=4, ensure_ascii=False)
    jsonLoad = json.loads(sonStr)
    url = "http://172.17.55.13:8090/trans/api/check"
    print(send_post_request(url, jsonLoad))
    print("请求完成")









