# -*- coding: UTF-8 -*-
from __future__ import unicode_literals
from __future__ import print_function

import os
import shutil
import sys
import zipfile
import requests


def get_app_token():
    """
     获取appToken
    :return:
    """
    body = {
        "appId": "csp",
        "appSecuret": "VoRPp7SmtSxF2uk59818hQ==",
        "tenantid": "devops",
        "language": "zh_CN"
    }
    url = "https://feature.kingdee.com:1026/patchdevops/api/getAppToken.do"
    response = requests.post(url=url, json=body)
    return response.json()['data']['app_token']


def get_access_token():
    app_token = get_app_token()
    json = {
        "user": "17752773362",
        "apptoken": app_token,
        "tenantid": "devops"
    }
    url = "https://feature.kingdee.com:1026/patchdevops/api/login.do"
    response = requests.post(url=url, json=json)
    return response.json()['data']['access_token']


def get_downLod_url(url, headers, jsonStr):
    """
    获取下载地址
    :param url: 请求接口地址
    :param headers 自定义请求头
    :param data: 请求体json内容
    :return:
    """
    response = requests.post(url=url, headers=headers, json=jsonStr)
    return response.json()


def download_file(url, local_path):
    # 发送GET请求
    response = requests.get(url=url, stream=True)

    # 检查请求是否成功
    if response.status_code == 200:
        # 打开本地文件，准备写入
        with open(local_path, 'wb') as f:
            # 将响应内容写入文件
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    f.write(chunk)
        print("文件下载成功，保存在：", local_path)
    else:
        print("文件下载失败，状态码：", response.status_code)


def unzip_file(filePath, local_path):
    with zipfile.ZipFile(filePath, 'r') as zipf:
        zipf.extractall(local_path)  # 将文件解压缩到指定目录


def unzip_files(source_file, target_folder):
    # 检查文件是否存在
    if not os.path.exists(source_file):
        print("源文件不存在")
        return

    # 解压文件
    with zipfile.ZipFile(source_file, 'r') as zip_ref:
        for member in zip_ref.infolist():
            # 检查文件是否为目录
            if member.is_dir():
                continue
            # 获取解压后的目标文件路径
            target_file = os.path.join(target_folder, os.path.basename(member.filename))
            # 创建目标文件夹
            os.makedirs(os.path.dirname(target_file), exist_ok=True)
            # 解压文件
            with zip_ref.open(member) as source, open(target_file, "wb") as target:
                shutil.copyfileobj(source, target)


def zip_folder(folder_path, zip_path):
    """
    压缩文件夹
    :param folder_path: 需要压缩的文件夹路径
    :param zip_path: 压缩后文件的保存路径（包含文件名）
    :return:
    """
    zipf = zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED)
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            absolute_path = os.path.join(root, file)
            relative_path = absolute_path[len(folder_path):]
            zipf.write(absolute_path, relative_path)
    zipf.close()


if __name__ == '__main__':
    currentVersion = sys.argv[1]
    branch = sys.argv[2]
    productNumber = sys.argv[3]
    moduleName = sys.argv[4]
    appName = sys.argv[5]
    envUrl = sys.argv[6]
    tmpUnzipPath = sys.argv[7]
    jarZipPath = sys.argv[8]

    # currentVersion = "6.0.1"
    # branch = "release"
    # productNumber = "P000398"
    # moduleName = "fi-gl"
    # appName = "gl"
    # envUrl = "https://feature.kingdee.com:1026/patchdevops"
    # tmpUnzipPath = "D:\\centos7内核文件\\"
    # jarZipPath = "D:\\CICD\\fi-cal.zip"

    try:
        access_token = get_access_token()
        headers = {'accesstoken': access_token}
        body = {
            "currentVersion": currentVersion,
            "branch": branch,
            "productNumber": productNumber,
            "appName": moduleName
        }
        url = envUrl + "/kapi/v2/poa/prompt/getResource"
        reponse = get_downLod_url(url, headers, body)
        print("请求提示语服务返回下载链接地址:" + str(reponse))
        status = reponse['status']
        errorCode = reponse['errorCode']
        isAllowPrompt = False
        if status is False:
            if errorCode != 200:
                raise RuntimeError("请求提示语服务返回状态错误，构建流程中断！请联系工号51249(朱祥德)协助解决！")
        zip_dl_url = reponse['data']
        if bool(zip_dl_url) and zip_dl_url.startswith("https://"):
            print("开始下载提示语适配zip包到本地")
            download_file(zip_dl_url + "&access_token=" + access_token, tmpUnzipPath + "/" + moduleName + "-mmp.zip")
            # 判断文件是否已经正常下载
            if os.path.exists(tmpUnzipPath + "/" + moduleName + "-mmp.zip"):
                print("开始第一层压缩包处理")
                unzip_file(tmpUnzipPath + "/" + moduleName + "-mmp.zip", tmpUnzipPath)
                try:
                    # 删除文件
                    print("删除下载zip包！")
                    os.remove(tmpUnzipPath + "/" + moduleName + "-mmp.zip")
                    print("开始第二层压缩包处理")
                    unzip_file(tmpUnzipPath + "/" + appName + "-mmp.zip", tmpUnzipPath)
                    print("删除解压的zip包！")
                    os.remove(tmpUnzipPath + "/" + appName + "-mmp.zip")
                    print("解压已经生产的应用jar的zip包！")
                    unzip_files(jarZipPath, tmpUnzipPath)
                    print("删除原应用jarzip包")
                    os.remove(jarZipPath)
                    print("生成新的zip包到原目录去")
                    zip_folder(tmpUnzipPath, jarZipPath)
                except Exception as e:
                    print("删除文件时发生错误：", e)
            else:
                raise requests.exceptions.RequestException("下载提示语zip包失败")
        else:
            print("返回下载地址为空，不执行合并zip包逻辑！")
    except requests.exceptions.RequestException as e:
        print('********************************************************************************')
        print('连接Devops接口失败，已重试3次，超时时间超过15秒，本次请求提示语适配服务失败！请联系工号51249(朱祥德)协助解决！')
        print('*******************************************************************************')
        raise RuntimeError("提示语适配失败，构建流程中断！请联系工号51249(朱祥德)协助解决！")
