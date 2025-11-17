# -*- coding: UTF-8 -*-
from __future__ import unicode_literals
import os
import json
import java_manifest
import sys
import requests
import time
import datetime
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util import Retry



def get_app_token():
    """
     获取appToken
    :return:
    """
    '''
    body = {
            "appId":"pipeline",
            "appKey":"eEpc2+xV7Qljg/Vaho/93Q==",
            "appSecuret":"eEpc2+xV7Qljg/Vaho/93Q==",
            "tenantid":"tenant_devcicd_test",
            "accountId":"202006031406211933",
            "language": "zh_CN"
            }
    '''
    body = {
        "appId": "trace",
        "appSecuret": "Untitled-1.avi123456",
        "tenantid": "devops",
        "accountId": "1543805405760606521",
        "language": "zh_CN"
    }
    url= "https://devops.kingdee.com:8000/api/getAppToken.do"
    #url= "https://feature.kingdee.com:1026/devcicd/api/getAppToken.do"
    s = requests.Session()
    s.mount('https://', HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    s.mount('https://', HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    response =  requests.post(url=url, json=body)
    print("当前获取app——token返回L")
    print(response.json())
    return response.json()['data']['app_token']


def get_access_token():
    app_token=get_app_token()
    '''
    json = {
            "user":"15271881457",
            "apptoken":app_token,
            "tenantid":"tenant_devcicd_test",
            "accountId":"202006031406211933"
           }
    '''

    json = {
        "user": "13848905872",
        "apptoken": app_token,
        "tenantid": "devops",
        "accountId": "1543805405760606521"
    }
    #url = "https://devops.kingdee.com:8000/api/login.do"
    url = "https://devops.kingdee.com:8000/api/login.do"
    s = requests.Session()
    s.mount('https://', HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    s.mount('https://', HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    response = requests.post(url=url, json=json)
    print("当前获取access_token返回L")
    print(response.json())
    return response.json()['data']['access_token']


def get_test_access_token():
    app_token=get_app_token()
    json = {
            "user":"15271881457",
            "apptoken":app_token,
            "tenantid":"tenant_devcicd_test",
            "accountId":"202006031406211933"
           }
    #url = "https://devops.kingdee.com:8000/api/login.do"
    url = "https://feature.kingdee.com:1026/devcicd/api/login.do"
    s = requests.Session()
    s.mount('https://', HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    s.mount('https://', HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    response = requests.post(url=url, json=json)
    print("当前获取access_token返回L")
    print(response.json())
    return response.json()['data']['access_token']


def start_scan(access_token,canCiStart,cosmicProductNumber,module_name,checkpoint,imageTag,commitId,jfrogKey,build_num,dlType,featureName,branch,commitAuthor, branch_type):
    engine = ["ENGINE-FORTIFY"]
    if canCiStart == "true":
       engine = ["ENGINE-CONSISTENCY","ENGINE-FORTIFY"]
    json = {
          "triggerType":"ci",
           "projectNumber": cosmicProductNumber+"-"+module_name,
           "moduleName": module_name,
           "startEngine": engine,
           "settingList":[
               {
                   "key":"CheckPointNumber",
                   "value":checkpoint
               },
               {
                   "key":"buildImageVersion",
                   "value": imageTag
               },
               {
                   "key": "commitAuthor",
                   "value": commitAuthor
               },
               {
                   "key":"commitId",
                   "value": commitId
               },
               {
                   "key":"packageType",
                   "value":"all"
               },
               {
                   "key":"jfrogKey",
                   "value": jfrogKey
               },
               {
                   "key":"buildNum",
                   "value": build_num
               },
               {
                   "key":"dlType",
                   "value": dlType
               },
               {
                   "key":"dependcyFeatureName",
                   "value": featureName
               },
               {
                   "key":"branch",
                   "value": branch
               },
               {
                   "key":"dmpProductNumber",
                   "value": cosmicProductNumber
               },
               {
                   "key": "branch_type",
                   "value": branch_type
               },
                {
                   "key": "branch_name",
                   "value": branch
               }
           ]
    }
    #url = "https://feature.kingdee.com:1026/devcicd/kapi/app/csp/CspScanWebApi"
    url = "https://devops.kingdee.com:8000/kapi/app/csp/CspScanWebApi"
    print(json)
   # jsonStr = json.dumps(json, default=lambda obj: obj.__dict__, sort_keys=True, indent=4,ensure_ascii=False)
    headers = {'accesstoken': access_token}
    s = requests.Session()
    s.mount('https://', HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    s.mount('https://', HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    response = requests.post(url=url,headers=headers, json=json)
    return response.json()


def login_out(accessToken):
     json = {"access_token":accessToken}
     # jsonStr = json.dumps(json, default=lambda obj: obj.__dict__, sort_keys=True, indent=4, ensure_ascii=False)
     #url = "https://devops.kingdee.com:8000/api/logout.do"
     url = "https://feature.kingdee.com:1026/devcicd/api/logout.do"
     headers = {'accesstoken': access_token}
     s = requests.Session()
     s.mount('https://', HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
     s.mount('https://', HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
     requests.post(url=url,headers=headers, json=json)


if __name__ == '__main__':
   module_name = sys.argv[1]
   canCiStart = sys.argv[2]
   imageTag = sys.argv[3]
   commitId = sys.argv[4]
   jfrogKey = sys.argv[5]
   build_num = sys.argv[6]
   dlType = sys.argv[7]
   featureName = sys.argv[8]
   branch = sys.argv[9]
   cosmicProductNumber = sys.argv[10]
   commitAuthor = sys.argv[11]
   branch_type = sys.argv[12]
   checkpoint = 'CP-XC-001'
   if branch == 'patch' or 'develop':
      checkpoint = 'CP-00000001'
   if branch == "release" or branch.startswith("hotfix_"):
      jfrogKey = 'baseline'
      checkpoint = 'CP-00000003'
   if branch.startswith("stable_"):
      jfrogKey = 'baseline'
      checkpoint = 'CP-00000005'
   if branch.startswith("asr-") or branch_type == 'tag':
      checkpoint = 'CP-XC-001'
      
   engine = "ENGINE-FORTIFY"
   if canCiStart == "true":
      engine = "ENGINE-CONSISTENCY","ENGINE-FORTIFY"
   try:
        access_token = get_access_token()
        result=start_scan(access_token,canCiStart,cosmicProductNumber,module_name,checkpoint,imageTag,commitId,jfrogKey,build_num,dlType,featureName,branch,commitAuthor,branch_type)
        print(result)
        # 执行登出请求
        login_out(access_token)
   except requests.exceptions.RequestException as e:
        print('********************************************************************************')
        print('连接Devops接口失败，已重试3次，超时时间超过15秒，本次请求CSP扫描平台失败！')
        print('*******************************************************************************')


