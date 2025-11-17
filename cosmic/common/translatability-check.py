# -*- coding: UTF-8 -*-
from __future__ import unicode_literals
import os
import json
import java_manifest
import sys
import requests
import time

class HardCode:
      scmUrl = ""
      scmType = ""
      domainName = ""
      cloudName = ""
      appName = ""
      branchName = ""
      operator = ""
      commitId = ""
      buildId = ""

      def __init__(self, scmUrl, scmType, domainName, cloudName, appName, branchName, operator, commitId, buildId):
          self.scmUrl = scmUrl
          self.scmType = scmType
          self.domainName = domainName
          self.cloudName = cloudName
          self.appName = appName
          self.branchName = branchName
          self.operator = operator
          self.commitId = commitId
          self.buildId = buildId

def get_result(url, jsonStr):
    """
    更新构建过程信息
    :param url: 请求接口地址
    :param data: 请求体json内容
    :return:
    """
    response = requests.post(url=url, json=jsonStr)
    return response.json()

if __name__ == '__main__':
   scmUrl = sys.argv[1]
   scmType = sys.argv[2]
   domainName = sys.argv[3]
   cloudName = sys.argv[4]
   appName = sys.argv[5]
   branchName = sys.argv[6]
   operator = sys.argv[7]
   commitId = sys.argv[8]
   buildId = sys.argv[9]
   hardCode = HardCode(scmUrl,scmType,domainName,cloudName,appName,branchName,operator,commitId,buildId)
   sonStr = json.dumps(hardCode, default=lambda obj: obj.__dict__, sort_keys=True, indent=4, ensure_ascii=False)
   jsonLoad = json.loads(sonStr)
   url = "http://172.17.55.20:8090/trans/api/check"
   result = get_result(url, jsonLoad)
   print(result)
   assert(result['status'] == 0), "多语言硬编码检查无法通过!"


