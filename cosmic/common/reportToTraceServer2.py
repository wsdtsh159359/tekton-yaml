# -*- coding: UTF-8 -*-
from __future__ import unicode_literals
import os
import json
import re

import java_manifest
import sys
import requests
import time
import datetime
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util import Retry


class AppZip:
    appZipId = " "
    appZipName = ""
    projectName = ""
    cloudName = ""
    appName = ""
    generateTime = ""
    generateNum = ""
    branchName = ""
    scmUrl = ""
    commitId = ""
    artifactoryUrl = ""
    uploadTime = ""
    triggerName = ""
    jarList = []
    appMD5 = ""
    productNum = ""
    generalField = {}

    def __init__(self, appZipId, appZipName, projectName, cloudName, appName, generateTime, generateNum, branchName,
                 scmUrl, commitId, artifactoryUrl, uploadTime, triggerName, jarList, appMD5, generalField, productNum):
        self.appZipId = appZipId
        self.appZipName = appZipName
        self.projectName = projectName
        self.cloudName = cloudName
        self.appName = appName
        self.generateTime = generateTime
        self.generateNum = generateNum
        self.branchName = branchName
        self.scmUrl = scmUrl
        self.commitId = commitId
        self.artifactoryUrl = artifactoryUrl
        self.uploadTime = uploadTime
        self.triggerName = triggerName
        self.jarList = jarList
        self.appMD5 = appMD5
        self.productNum = productNum
        self.generalField = generalField


class GeneralField:
    jfrogKey = ""
    buildImageVersion = ""
    dlType = ""
    dependcyFeatureName = ""

    def __init__(self, jfrogKey, buildImageVersion, dlType, dependcyFeatureName):
        self.jfrogKey = jfrogKey
        self.buildImageVersion = buildImageVersion
        self.dlType = dlType
        self.dependcyFeatureName = dependcyFeatureName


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

    def __init__(self, dmZipId, dmZipName, generateTool, generateNum, generateTime, artifactoryUrl, uploadTime,
                 branchName, commitId, triggerName, projectName, cloudName, appName, scmUrl, dmMD5, productNum):
        self.dmZipId = dmZipId
        self.dmZipName = dmZipName
        self.generateTool = generateTool
        self.generateNum = generateNum
        self.generateTime = generateTime
        self.artifactoryUrl = artifactoryUrl
        self.uploadTime = uploadTime
        self.branchName = branchName
        self.commitId = commitId
        self.commitId = commitId
        self.triggerName = triggerName
        self.projectName = projectName
        self.cloudName = cloudName
        self.appName = appName
        self.scmUrl = scmUrl
        self.dmMD5 = dmMD5
        self.productNum = productNum


class JarDTO:
    jarId = ""

    jarName = ""
    jarVersion = ""
    buildTime = ""
    buildNum = ""
    branchName = ""
    commitId = ""
    lastCommiter = ""
    buildJDK = ""
    buildImage = ""
    buildTool = ""
    projectName = ""
    cloudName = ""
    appName = ""
    scmUrl = ""
    actualJarName=""

    def __init__(self, jarId, jarName, jarVersion, buildTime, buildNum, branchName, commitId, lastCommiter, buildJDK,
                 buildImage, buildTool, projectName, cloudName, appName, scmUrl,actualJarName):
        self.jarId = jarId
        self.jarName = jarName
        self.jarVersion = jarVersion
        self.buildTime = buildTime
        self.buildNum = buildNum
        self.branchName = branchName
        self.commitId = commitId
        self.lastCommiter = lastCommiter
        self.buildJDK = buildJDK
        self.buildImage = buildImage
        self.buildTool = buildTool
        self.projectName = projectName
        self.cloudName = cloudName
        self.appName = appName
        self.scmUrl = scmUrl
        self.actualJarName = actualJarName


class AppDependcyList:
    trd = []
    bos = []
    biz = []

    def __init__(self, trd, bos, biz):
        self.biz = biz
        self.bos = bos
        self.trd = trd


class BuildArtInfo:
    appZipList = []
    dmZipList = []
    appDependcyList = []
    def __init__(self, appZipList, dmZipList, appDependcyList):
        self.appZipList = appZipList
        self.dmZipList = dmZipList
        self.appZipList = appDependcyList


def get_buildInfo_jsonStr(jar_dir_path, jarZipExsit, dmZipExsit, cloudName, appName, branchName, buildNum, scmUrl,
                          commitId, artifactoryUrl, triggerName, buildTime, uploadTime, imageTag, sql_build_version,
                          appMD5, dmMD5, jfrogKey, buildImageVersion, dlType, dependcyFeatureName, productNum,packageJsonExsit,package_json_path):
    """
    @:param jar_dir_path 构建出来的jar包文件夹路径
    @:param jarZipExsit jarZip是否存在
    @:param dmZipExsit dmZip是否存在
    @:param cloudName 云名称
    @:param appName 应用名称
    @:param branchName 分支名称
    @:param buildNum 构建编号
    @:param scmUrl 仓库地址
    @:param commitId 代码提交ID
    @:param artifactoryUrl 制品地址
    @:param triggerName 触发人名称
    @:param buildTime 构建时间
    @:param uploadTime 上传时间
    @:param imageTag 镜像版本
    @:param sql_build_version sql版本
    @:param appMD5 应用制品MDS
    @:param dmMD5  元数据MDS
    @:jfrogKey 制品库标识
    @:buildImageVersion 构建版本镜像
    @:dlType 下载依赖类型
    @:dependcyFeatureName 下载依赖逻辑目录名称
    @:param packageJsonExsit 是否存在package.json
    @:param package_json_path package.json的路径
    获取构建信息Json字符串
    :return:
    """
    module_name = "{cloudName}-{appName}".format(cloudName=cloudName, appName=appName)
    appZipList = []
    appDependcyList = []
    if jarZipExsit == "true":
        appZipId = "{mdoule_name}.{branchName}.{buildNum}".format(mdoule_name=module_name, branchName=branchName,
                                                                  buildNum=buildNum)
        appZipName = "{mdoule_name}.zip".format(mdoule_name=module_name)
        projectName = "{mdoule_name}".format(mdoule_name=module_name)
        buidlImage = "172.17.54.12:1180/devops/build:{imageTag}".format(imageTag=imageTag)
        jarList = get_jar_list(jar_dir_path, buildTime, buildNum, branchName, commitId, triggerName,
                               "1.8.0_121 (Oracle Corporation 25.121-b13)", buidlImage, "Gradle 3.2.1", projectName,
                               cloudName, appName, scmUrl)
        generalField = GeneralField(jfrogKey, buildImageVersion, dlType, dependcyFeatureName)
        appZip = AppZip(appZipId, appZipName, projectName, cloudName, appName, buildTime, buildNum, branchName, scmUrl,
                        commitId, artifactoryUrl, uploadTime, triggerName, jarList, appMD5, generalField, productNum)
        appZipList.append(appZip)
        #TODO 解析package.json
        if packageJsonExsit == "true":
           appDependcyList=getAppDependcyList(package_json_path)
    dmZipList = []
    if dmZipExsit == "true":
        dmZipId = "{module_name}-dm-{sql_build_version}.{branchName}.{buildNum}".format(module_name=module_name,
                                                                                        sql_build_version=sql_build_version,
                                                                                        branchName=branchName,
                                                                                        buildNum=buildNum)
        dmZipName = "{module_name}-dm-{sql_build_version}.zip".format(module_name=module_name,
                                                                      sql_build_version=sql_build_version)
        dmZipDto = DmZipDTO(dmZipId, dmZipName, "bos-upgrade-1.0.jar", buildNum, buildTime, artifactoryUrl, uploadTime,
                            branchName, commitId, triggerName, module_name, cloudName, appName, scmUrl, dmMD5,
                            productNum)
        dmZipList.append(dmZipDto)

    buildArtInfo = BuildArtInfo(appZipList, dmZipList,appDependcyList)
    sonStr = json.dumps(buildArtInfo, default=lambda obj: obj.__dict__, sort_keys=True, indent=4, ensure_ascii=False)
    return sonStr


def time_to_str(time_sjc):
    """
    时间戳转格式化时间年-月-日 时-分-秒
    :param time_sjc:
    :return:
    """
    data_sj = time.localtime(int(time_sjc) + 8 * 60 * 60)
    time_str = time.strftime("%Y-%m-%d %H:%M:%S", data_sj)
    return time_str


def getFilePathList(path, filetype):
    pathList = []
    for root, dirs, files in os.walk(path):
        for file in files:
            if file.endswith(filetype):
                pathList.append(os.path.join(root, file))
    return pathList


def get_jar_list(jar_dir_Path, build_time, build_num, branch_name, commit_id, latest_committer, build_jdk, build_image,
                 build_tool, project_name, cloud_name, app_name, scm_url):
    """
    获取构建出来的包下面的jar包信息
    :param jar_dir_Path: 生成 jar文件的路径
    :param build_time: 构建时间
    :param build_num: 构建编码
    :param branch_name:  分支名称
    :param commit_id: 提交ID
    :param latest_committer:  最新提交人
    :param build_jdk: 构建jdk版本号
    :param build_image: 构建镜像
    :param build_tool: 构建工具
    :param project_name: 工程名称
    :param cloud_name: 云名称
    :param app_name: 应用名称
    :param scm_url: 源码仓库地址
    :return: jar_list
    """
    jar_path_list = getFilePathList(jar_dir_Path, ".jar")
    jar_list = []
    for jar_name in jar_path_list:
        manifest = java_manifest.from_jar("{jar_name}".format(jar_name=jar_name))
        strlist = jar_name.split('/')[1]
        jar = strlist.replace("-1.0.jar", "")
        actualJarName = jar_name.split('/')[-1]
        jar_dto = JarDTO(manifest[0]['jarId'], jar, "1.0.0-SNAPSHOT", build_time, build_num, branch_name, commit_id,
                         latest_committer, build_jdk, build_image, build_tool, project_name, cloud_name, app_name,
                         scm_url,actualJarName)
        jar_list.append(jar_dto)
    return jar_list


comment_re = re.compile(
    '(^)?[^\S\n]*/(?:\*(.*?)\*/[^\S\n]*|/[^\n]*)($)?',
    re.DOTALL | re.MULTILINE
)


def getAppDependcyList(path):
    trdArray = []
    bosArray = []
    bizArray = []

    with open(path) as json_file:
        content = ''.join(json_file.readlines())
        match = comment_re.search(content)
        while match:
            content = content[:match.start()] + content[match.end():]
            match = comment_re.search(content)
        data = json.loads(content)
        if 'develop' in data:
            lib_info = data['develop']
        elif 'hotfix' in data:
            lib_info = data['hotfix']
        else:
            raise RuntimeError('请按照规范编写package.json文件,仔细检查json文件格式')
        if 'bos' in lib_info:
            bos = lib_info['bos']
            for bos_lib in bos:
                bosArray.append(bos_lib)
        if 'trd' in lib_info:
            trd = lib_info['trd']
            for trd_lib in trd:
                trdArray.append(trd_lib)
        if 'biz' in lib_info:
            biz = lib_info['biz']
            for biz_lib in biz:
                bizArray.append(biz_lib)
        appDependcyList=json.dumps(AppDependcyList(trdArray,bosArray,bizArray), default=lambda obj: obj.__dict__, sort_keys=True, indent=4, ensure_ascii=False)
        return appDependcyList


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


if __name__ == '__main__':
    jar_dir_path = sys.argv[1]
    jarZipExsit = sys.argv[2]
    dmZipExsit = sys.argv[3]
    cloudName = sys.argv[4]
    appName = sys.argv[5]
    branchName = sys.argv[6]
    buildNum = sys.argv[7]
    scmUrl = sys.argv[8]
    commitId = sys.argv[9]
    artifactoryUrl = sys.argv[10]
    triggerName = sys.argv[11]
    buildTime = sys.argv[12]
    uploadTime = int(round(time.time() * 1000))
    imageTag = sys.argv[13]
    sql_build_version = sys.argv[14]
    appMD5 = sys.argv[15]
    dmMD5 = sys.argv[16]
    jfrogKey = sys.argv[17]
    buildImageVersion = sys.argv[18]
    dlType = sys.argv[19]
    dependcyFeatureName = sys.argv[20]
    productNum = sys.argv[21]
    packageJsonExsit = sys.argv[22]
    package_json_path= sys.argv[23]
    jsonStr = get_buildInfo_jsonStr(jar_dir_path, jarZipExsit, dmZipExsit, cloudName, appName, branchName, buildNum,
                                    scmUrl, commitId, artifactoryUrl, triggerName, buildTime, uploadTime, imageTag,
                                    sql_build_version, appMD5, dmMD5, jfrogKey, buildImageVersion, dlType,
                                    dependcyFeatureName, productNum, packageJsonExsit, package_json_path)
    jsonLoad = json.loads(jsonStr)
    try:
        access_token = get_access_token()
        headers = {'accesstoken': access_token}
        url = "https://feature.kingdee.com:1026/devcicd/kapi/app/trace/uploadBuildArtInfo"
        print(upload_trace_server(url, headers, jsonLoad))
    except requests.exceptions.RequestException as e:
        print('********************************************************************************')
        print('连接Devops接口失败，已重试3次，超时时间超过15秒，本次请求上报追溯服务失败！')
        print('*******************************************************************************')
