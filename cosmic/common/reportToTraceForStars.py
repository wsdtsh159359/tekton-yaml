# -*- coding: UTF-8 -*-
from __future__ import unicode_literals
from __future__ import print_function
import os
import json
import sys
import requests
import time
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util import Retry


class ArtMeta:

    metaKey = ""
    metaValue = ""
    metaDesc = ""

    def __init__(self,metaKey,metaValue,metaDesc):
        self.metaKey = metaKey
        self.metaValue = metaValue
        self.metaDesc = metaDesc


class DmZipDTO:
    dmZipId = ""
    dmZipName = ""
    generateTool = ""
    generateNum = ""
    generateTime = ""
    artifactoryUrl = ""
    uploadTime = ""
    branchName = ""
    commitId = ""
    triggerName = ""
    projectName = ""
    cloudName = ""
    appName = ""
    scmUrl = ""
    dmMD5 = ""
    productNum = ""
    tagName = ""
    artMetaList = []

    def __init__(self, dmZipId, dmZipName, generateTool, generateNum, generateTime, artifactoryUrl, uploadTime,
                 branchName, commitId, triggerName, projectName, cloudName, appName, scmUrl, dmMD5, productNum, tagName,
                 artMetaList):
        self.dmZipId = dmZipId
        self.dmZipName = dmZipName
        self.generateTool = generateTool
        self.generateNum = generateNum
        self.generateTime = generateTime
        self.artifactoryUrl = artifactoryUrl
        self.uploadTime = uploadTime
        self.branchName = branchName
        self.commitId = commitId
        self.triggerName = triggerName
        self.projectName = projectName
        self.cloudName = cloudName
        self.appName = appName
        self.scmUrl = scmUrl
        self.dmMD5 = dmMD5
        self.productNum = productNum
        self.tagName = tagName
        self.artMetaList = artMetaList


class ImageInfo:
    """
      镜像包信息
    """
    imageId = ""
    imageTag = ""
    imageName = ""
    digest = ""
    projectName = ""
    uploadTime = ""
    branchName = ""
    tagName = ""
    commitId = ""
    triggerName = ""
    appName = ""
    generateNum = ""
    scmUrl = ""
    cloudName = ""
    productNum = ""
    artMetaList = []

    def __init__(self, imageId, imageTag, imageName, digest, projectName, uploadTime, branchName, tagName, commitId,
                 triggerName, appName, generateNum, scmUrl, cloudName, productNum, artMetaList):
        self.imageId = imageId
        self.imageTag = imageTag
        self.imageName = imageName
        self.digest = digest
        self.projectName = projectName
        self.uploadTime = uploadTime
        self.branchName = branchName
        self.tagName = tagName
        self.commitId = commitId
        self.triggerName = triggerName
        self.appName = appName
        self.generateNum = generateNum
        self.scmUrl = scmUrl
        self.cloudName = cloudName
        self.productNum = productNum
        self.artMetaList = artMetaList


class BuildArtInfo:
    imageList = []
    dmZipList = []

    def __init__(self, imageList, dmZipList):
        self.imageList = imageList
        self.dmZipList = dmZipList


def get_build_info(imageTag, imageName, digest, uploadTime, branchName, tagName,
                          commitId, triggerName, appName, generateNum, scmUrl, cloudName, productNum, metaKey,metaValue,metaDesc,dmArtifactPath,dmMD5):
    """
    获取镜像、元数据信息
    :param imageTag:  镜像标签
    :param imageName: 镜像宁城
    :param digest: 镜像digest
    :param uploadTime: 上传时间
    :param branchName: 分支名称
    :param tagName: 源代码tag名称
    :param commitId: 源代码commitId
    :param triggerName: 触发人信息
    :param appName: 应用名称
    :param generateNum: 构建号
    :param scmUrl: 源码库地址
    :param cloudName: 云名称
    :param productNum: 产品名称
    :param metaKey: 制品属性key
    :param metaValue: 制品属性value
    :param metaDesc: 制品属性描述
    :param dmArtifactPath 元数据存储地址
    :param dmMD5 元数据MD5值
    :return:
    """
    module_name = "{cloudName}-{appName}".format(cloudName=cloudName, appName=appName)
    imageList = []
    imageId = "{module_name}.{branchName}.{generateNum}".format(module_name=module_name, branchName=branchName,
                                                             generateNum=generateNum)
    artMetaList = getArtMetaList(metaKey, metaValue, metaDesc)
    image_info = ImageInfo(imageId, imageTag, imageName, digest, module_name, uploadTime, branchName, tagName,
                           commitId, triggerName, appName, generateNum, scmUrl, cloudName, productNum, artMetaList)
    imageList.append(image_info)
    dmZipList = []
    sql_build_version="1.x"
    dmZipId = "{module_name}-dm-{sql_build_version}.{branchName}.{generateNum}".format(module_name=module_name,
                                                                                    sql_build_version=sql_build_version,
                                                                                    branchName=branchName,
                                                                                    generateNum=generateNum)
    dmZipName = "{module_name}-dm-{sql_build_version}.zip".format(module_name=module_name,
                                                                  sql_build_version=sql_build_version)
    dmZipDto = DmZipDTO(dmZipId, dmZipName, "bos-upgrade-1.0.jar", generateNum, uploadTime, dmArtifactPath, uploadTime,
                 branchName, commitId, triggerName, module_name, cloudName, appName, scmUrl, dmMD5, productNum, tagName,
                 artMetaList)
    dmZipList.append(dmZipDto)
    buildArtInfo = BuildArtInfo(imageList, dmZipList)
    return buildArtInfo


def getArtMetaList(metaKey,metaValue,metaDesc):
    artMetaList = []
    artMeta = ArtMeta(metaKey, metaValue, metaDesc)
    artMetaList.append(artMeta)
    return artMetaList






def get_app_token():
    """
     获取appToken
    :return:
    """
    body = {
        "appId": "pipeline",
        "appSecuret": "eEpc2+xV7Qljg/Vaho/93Q==",
        "tenantid": "tenant_devcicd_test",
        "accountId": "202006031406211933",
        "language": "zh_CN"
    }
    url = "https://feature.kingdee.com:1026/devcicd/api/getAppToken.do"
    s = requests.Session()
    s.mount('https://',
            HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    s.mount('https://',
            HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    response = requests.post(url=url, json=body)
    return response.json()['data']['app_token']


def get_access_token():
    app_token = get_app_token()
    json = {
        "user": "15271881457",
        "apptoken": app_token,
        "tenantid": "tenant_devcicd_test",
        "accountId": "202006031406211933"
    }
    s = requests.Session()
    s.mount('https://',
            HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    s.mount('https://',
            HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    url = "https://feature.kingdee.com:1026/devcicd/api/login.do"
    response = requests.post(url=url, json=json)
    return response.json()['data']['access_token']


def upload_trace_server(url, headers, jsonStr):
    """
    上传追溯服务
    :param url: 请求接口地址
    :param headers 自定义请求头
    :param data: 请求体json内容
    :return:
    """
    print("上报开始时间")
    print(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(time.time())))
    s = requests.Session()
    s.mount('https://',
            HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    s.mount('https://',
            HTTPAdapter(max_retries=Retry(total=3, allowed_methods=frozenset(['GET', 'POST']))))  # 设置 post()方法进行重访问
    response = requests.post(url=url, headers=headers, json=jsonStr)
    print("上报结束时间")
    print(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(time.time())))
    return response.json()


def remove_u(obj):
    if isinstance(obj, str):
        return obj.encode('utf-8').decode('utf-8')
    elif isinstance(obj, list):
        return [remove_u(item) for item in obj]
    elif isinstance(obj, dict):
        return {remove_u(key): remove_u(value) for key, value in obj.items()}
    else:
        return obj



if __name__ == '__main__':
    imageName = sys.argv[1]
    imageTag = imageName.split(":")[1]
    digest = sys.argv[2]
    uploadTime = int(round(time.time() * 1000))
    branchName = sys.argv[3]
    tagName = sys.argv[4]
    commitId = sys.argv[5]
    triggerName = sys.argv[6]
    appName = sys.argv[7]
    generateNum = sys.argv[8]
    scmUrl = sys.argv[9]
    cloudName = sys.argv[10]
    productNum = sys.argv[11]
    metaKey = sys.argv[12]
    metaValue = sys.argv[13]
    metaDesc = sys.argv[14]
    dmArtifactPath = sys.argv[15]
    dmMD5 = sys.argv[16]

    #imageExsit = "true"
    #imageName = "reg.jdy.com/v7/crm_feat:bos5041_9e096e686_1c29965"
    #imageTag = imageName.split(":")[1]
    #digest = "bos50419e096e6861c29965"
    #uploadTime = int(round(time.time() * 1000))
    #branchName = "feat-2310A"
    #tagName = "feat-2310A"
    #commitId = "1c29965d79bbb874588268bcb29e7732dddaba66"
    #triggerName = "gaowei"
    #appName = "crm"
    #generateNum = "202311011400306"
    #scmUrl = "http://gitlab.kingdee.com/xc/crm.git"
    #cloudName = "xc"
    #productNum = "jdyV7"
    #metaKey = "feat_qac"
    #metaValue = "true"
    #metaDesc = "敏态标准"
    #dmArtifactPath = "/var"
    #dmMD5 = "null"
    buildArtInfo = get_build_info(imageTag, imageName, digest, uploadTime, branchName, tagName,
                          commitId, triggerName, appName, generateNum, scmUrl, cloudName, productNum, metaKey,metaValue,metaDesc,dmArtifactPath,dmMD5)
    jsonStr = json.dumps(buildArtInfo, default=lambda obj: obj.__dict__, sort_keys=True, indent=4, ensure_ascii=False)
    jsonLoad = json.loads(jsonStr)
    print(jsonLoad)
    try:
        access_token = get_access_token()
        headers = {'accesstoken': access_token}
        url = "https://feature.kingdee.com:1026/devcicd/kapi/app/trace/uploadBuildArtInfo"
        print(upload_trace_server(url, headers, jsonLoad))
    except requests.exceptions.RequestException as e:
        print('********************************************************************************')
        print('连接Devops接口失败，已重试3次，超时时间超过15秒，本次请求上报追溯服务失败！')
        print('*******************************************************************************')
