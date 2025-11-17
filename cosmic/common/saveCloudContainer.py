#!/usr/bin/env python3
# -*- coding:utf-8 -*-
# Author:chris_min
import sys
import os
import json
import logging
from urllib import parse

import requests
import time


def request_post_json(url, params, headers):
    resp = requests.post(url, data=json.dumps(params), headers=headers)
    return resp


def request_post_form(url, params, headers):
    payload = parse.urlencode(params)
    resp = requests.post(url, data=parse.unquote_plus(payload), headers=headers)
    return resp


def request_get(url, headers):
    resp = requests.get(url, headers=headers)
    return resp


def request_put_form(url, params, headers):
    payload = parse.urlencode(params)
    resp = requests.put(url, data=parse.unquote_plus(payload), headers=headers)
    return resp


'''创建容器服务'''


def refreshContainers(params, headers):
    queryParams = {
        "region": params['region'],
        "pid": params['pid'],
        "sname": params['sname']
    }
    containerInfo = queryContainerInfo(queryParams, headers)
    if containerInfo:
        logging.info("容器已存在，正在修改容器!")
        modifyParams = {
            "region": params['region'],
            "pid": params['pid'],
            "sname": params['sname'],
            "desc": params['desc'],
            "image_url": params['image_url'],
            "resources": params['resources'],
            "replicas": params['replicas'],
            "envs": params['envs']
        }
        if 'port' in params:
            portParams = params['port']
            modifyParams["port"] = portParams
        modifyContainerInfo(modifyParams, headers)
        return 1
    else:
        logging.info("容器不存在，正在创建容器!")
        createContainers(containerParams, headers)
        return 0


def createContainers(params, headers):
    url = 'https://api.kingdee.com/kcs/service'
    resp = request_post_form(url, params, headers).json()
    if resp['errcode'] == 0:
        logging.info("容器创建成功!")
    else:
        logging.error("容器创建失败！错误描述:%s" % resp['description'])
    return resp['errcode']


def createExternalDomain(params, headers):
    url = 'https://api.kingdee.com/kcs/access/external/domain'
    resp = request_post_form(url, params, headers).json()
    if resp['errcode'] == 0:
        logging.info("外部访问域名创建成功!")
    else:
        logging.error("外部访问域名创建失败！错误描述:%s" % resp['description'])
    return resp['errcode']


def createVolumn(params, headers):
    url = 'https://api.kingdee.com/kcs/volumn'
    resp = request_post_form(url, params, headers).json()
    if resp['errcode'] == 0:
        logging.info("存储创建成功!")
    else:
        logging.error("存储创建失败！错误描述:%s" % resp['description'])
    return resp['errcode']


def queryContainerInfo(params, headers):
    url = 'https://api.kingdee.com/kcs/service/info?region=%s&sname=%s&pid=%s' % (
    params['region'], params['sname'], params['pid'])
    resp = request_get(url, headers).json()
    if resp['errcode'] == 0:
        return resp['data']
    else:
        return None


def modifyContainerInfo(params, headers):
    url = 'https://api.kingdee.com/kcs/service'
    resp = request_put_form(url, params, headers).json()
    if resp['errcode'] == 0:
        logging.info("容器修改成功!")
    else:
        logging.error("容器修改失败！错误描述:%s" % resp['description'])
    return resp['errcode']


if __name__ == '__main__':
    print("开始创建或更新容器")
    # containersJson = sys.argv[1]
    envType = sys.argv[1]
    cname = sys.argv[2]
    cloud_name = sys.argv[3]
    app_name = sys.argv[4]
    app_store_url = sys.argv[5]
    container_name_prefix = cname.replace("_", "-")
    container = {
      "clustername": cname,
      "cname": cname,
      "cname_port": "8080",
      "commonConfigName": "baseline-smoke",
      "cpu": "1000",
      "desc": "",
      "envsList": [
        {
          "k": "appName",
          "v": container_name_prefix+"-"+cloud_name+"-"+app_name
        },
        {
          "k": "appIds",
          "v": app_name
        },
        {
          "k": "BIZLIBS",
          "v": cloud_name+"-"+app_name+",sys.xml"
        }
      ],
      "image_url":"kcr.kingdee.com/ierp/release/mservice:5.0.001",
      "mem":"3072",
      "pid":"632431",
      "region":"xkqjb",
      "replicas":"1",
      "service_open":"yes",
      "sname":container_name_prefix+"-"+cloud_name+"-"+app_name,
      "sname_port":"8080"
    }
    headers = {
        'Content-type': 'application/x-www-form-urlencoded',
        'X-Api-ClientID': '201338',
        'X-Api-ClientSecret': '67830cd739f253e1febdfdac0074da9c',
        'X-Console-Ukey': '15211167853279d2482aa84345b2f321'
    }
    pid = int(container['pid'])
    cname = container['cname']
    desc = container['desc']
    cpu = int(container['cpu'])
    mem = int(container['mem'])
    replicas = int(container['replicas'])
    imageUrl = container['image_url']
    sname = container['sname']
    region = container['region']
    envsList = container['envsList']
    cnamePort = int(container['cname_port'])
    snamePort = int(container['sname_port'])
    clusterName = container['clustername']
    commonConfigName = container['commonConfigName']
    vlName = clusterName.replace("_", "-")
    configUrl = "null"
    print("开始刷新容器:%s" % sname)
    resourcesParams = {
        "max_CPU": cpu,
        "max_mem": mem
    }
    replicasParams = {
        "type": 1,
        "num": replicas
    }
    if envType == "baseline":
        envsParams = {
            "env": envsList,
            "env_map": [
                {
                    "k": "",
                    "group": commonConfigName,
                    "mkey": "0"
                }
            ]
        }
    elif envType == "master":
        envsParams = {
                    "env": envsList,
                    "env_map": [
                        {
                            "k": "",
                            "group": "master-smoke",
                            "mkey": "0"
                        }
                    ]
        }
    else:
        envsParams = {
            "env": envsList
        }
    if "bos-all" in sname:
        portParams = [{
            "pro": "TCP",
            "cport": cnamePort,
            "sport": snamePort
        }]
        containerParams = {
            "region": region,
            "cname": cname,
            "pid": pid,
            "sname": sname,
            "desc": desc,
            "image_url": imageUrl,
            "resources": json.dumps(resourcesParams),
            "replicas": json.dumps(replicasParams),
            "port": json.dumps(portParams),
            "envs": json.dumps(envsParams)
        }
        refreshStatus = refreshContainers(containerParams, headers)
        if refreshStatus == 0:
            time.sleep(3)
            domainParams = {
                "region": region,
                "domain": "%s-%s.kcssz.cloud.kingdee.com" % (vlName, pid),
                "pid": pid,
                "rules": json.dumps([
                    {
                        "path": "/",
                        "port": snamePort,
                        "sname": "%s-bos-all" % vlName
                    }
                ])
            }
            print("开始创建外部访问域名:%s" % sname)
            createExternalDomain(domainParams, headers)
    elif "qing" in sname:
        queryParams = {
            "region": region,
            "pid": pid,
            "sname": sname
        }
        containerInfo = queryContainerInfo(queryParams, headers)
        if containerInfo:
            print("容器已存在，正在修改容器!")
            modifyParams = {
                "region": region,
                "pid": pid,
                "sname": sname,
                "desc": desc,
                "image_url": imageUrl,
                "resources": json.dumps(resourcesParams),
                "replicas": json.dumps(replicasParams),
                "envs": json.dumps(envsParams)
            }
            modifyContainerInfo(modifyParams, headers)
        else:
            print("容器不存在.开始创建存储:%s" % sname)
            volumnParams = {
                "region": region,
                "name": "%s-test" % vlName,
                "pid": pid,
                "type": 2,
                "size": 2
            }
            createStatus = createVolumn(volumnParams, headers)
            if createStatus == 0:
                time.sleep(3)
                containerParams = {
                    "region": region,
                    "cname": cname,
                    "pid": pid,
                    "typeid": 2,
                    "sname": sname,
                    "desc": desc,
                    "image_url": imageUrl,
                    "resources": json.dumps(resourcesParams),
                    "replicas": json.dumps(replicasParams),
                    "envs": json.dumps(envsParams),
                    "volumn": json.dumps([{
                        "name": "%s-test" % vlName,
                        "mount_path": "/var/data/QingStorage",
                        "vtypeid": 2
                    }])
                }
                createContainers(containerParams, headers)
    else:
        containerParams = {
            "region": region,
            "cname": cname,
            "pid": pid,
            "sname": sname,
            "desc": desc,
            "image_url": imageUrl,
            "resources": json.dumps(resourcesParams),
            "replicas": json.dumps(replicasParams),
            "envs": json.dumps(envsParams)
        }
        refreshContainers(containerParams, headers)
    print("执行完成")