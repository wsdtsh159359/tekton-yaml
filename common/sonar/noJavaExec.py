# -*- coding: UTF-8 -*-
from __future__ import unicode_literals
import json
import sys
import requests
import time


def getZeroJsonToCsp(product, buildNum, runId, version, checkPointNum, moduleName, serverId, branch, taskId):
    '''
    生成没有java文件时模拟sonarqube后台webhook请求json数据，模拟正常情况下的请求CSP扫描平台接口做质量门禁上报用
    :param product: 产品编码
    :param buildNum: 构建编号
    :param runId: PIPELINE运行ID
    :param version: 代码库commitId
    :param checkPointNum: 质量门禁检查点
    :param moduleName: 模块名称(云-应用)
    :param serverId: sonarqube服务ID
    :param branch: 分支名称
    :param taskId: PIPELINE任务ID
    :return:
    '''
    now_time = time.strftime('%Y-%m-%dT%H:%M:%S+0800', time.localtime(time.time()))
    projectKey = product+"-"+moduleName
    data = {
        "serverUrl": "http://localhost:9000/other/sonarqube",
        "taskId": "AXy2PBVTy-lVQc6RcHb0",
        "status": "SUCCESS",
        "analysedAt": now_time,
        "revision": "7e9bb812414765c5710e19704b8359f5efbe70ce",
        "changedAt": now_time,
        "project": {
            "key": projectKey,
            "name": "noJava",
            "url": "http://localhost:9000/other/sonarqube/dashboard?id="+projectKey
        },
        "branch": {
            "name": branch,
            "type": "BRANCH",
            "isMain": True,
            "url": "http://localhost:9000/other/sonarqube/dashboard?id="+projectKey
        },
        "qualityGate": {
            "name": "test",
            "status": "OK",
            "conditions": [
                {
                    "metric": "new_reliability_rating",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "0"
                },
                {
                    "metric": "reliability_rating",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "0"
                },
                {
                    "metric": "new_security_rating",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "0"
                },
                {
                    "metric": "lines",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "999999999"
                },
                {
                    "metric": "security_rating",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "0"
                },
                {
                    "metric": "new_maintainability_rating",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "4"
                },
                {
                    "metric": "sqale_rating",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "4"
                },
                {
                    "metric": "new_coverage",
                    "operator": "LESS_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "0"
                },
                {
                    "metric": "coverage",
                    "operator": "LESS_THAN",
                    "value": "0.0",
                    "status": "OK",
                    "errorThreshold": "0"
                },
                {
                    "metric": "new_duplicated_lines_density",
                    "operator": "GREATER_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "100"
                },
                {
                    "metric": "duplicated_lines_density",
                    "operator": "GREATER_THAN",
                    "value": "0.0",
                    "status": "OK",
                    "errorThreshold": "100"
                },
                {
                    "metric": "blocker_violations",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "branch_coverage",
                    "operator": "LESS_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "0"
                },
                {
                    "metric": "bugs",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "code_smells",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "cognitive_complexity",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "complexity",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "conditions_to_cover",
                    "operator": "GREATER_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "confirmed_issues",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "critical_violations",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "duplicated_blocks",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "duplicated_files",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "duplicated_lines",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "effort_to_reach_maintainability_rating_a",
                    "operator": "GREATER_THAN",
                    "value": "1393",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "false_positive_issues",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "info_violations",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "line_coverage",
                    "operator": "LESS_THAN",
                    "value": "0.0",
                    "status": "OK",
                    "errorThreshold": "0"
                },
                {
                    "metric": "lines_to_cover",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "major_violations",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "minor_violations",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_blocker_violations",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_branch_coverage",
                    "operator": "LESS_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "0"
                },
                {
                    "metric": "new_bugs",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_code_smells",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_conditions_to_cover",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_critical_violations",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_duplicated_blocks",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_duplicated_lines",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_info_violations",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_line_coverage",
                    "operator": "LESS_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "0"
                },
                {
                    "metric": "new_lines",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_lines_to_cover",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_major_violations",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_minor_violations",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_reliability_remediation_effort",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_security_hotspots_reviewed",
                    "operator": "LESS_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "0"
                },
                {
                    "metric": "new_security_remediation_effort",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_security_review_rating",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "4"
                },
                {
                    "metric": "new_sqale_debt_ratio",
                    "operator": "GREATER_THAN",
                    "value": "0.0",
                    "status": "OK",
                    "errorThreshold": "100"
                },
                {
                    "metric": "new_technical_debt",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_uncovered_conditions",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_uncovered_lines",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_violations",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "new_vulnerabilities",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "open_issues",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "reliability_remediation_effort",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "reopened_issues",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "security_hotspots_reviewed",
                    "operator": "LESS_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "0"
                },
                {
                    "metric": "security_remediation_effort",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "skipped_tests",
                    "operator": "GREATER_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "sqale_debt_ratio",
                    "operator": "GREATER_THAN",
                    "value": "0.0",
                    "status": "OK",
                    "errorThreshold": "100"
                },
                {
                    "metric": "sqale_index",
                    "operator": "GREATER_THAN",
                    "value": "2984",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "test_errors",
                    "operator": "GREATER_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "test_execution_time",
                    "operator": "GREATER_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "test_failures",
                    "operator": "GREATER_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "test_success_density",
                    "operator": "LESS_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "0"
                },
                {
                    "metric": "tests",
                    "operator": "LESS_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "0"
                },
                {
                    "metric": "uncovered_conditions",
                    "operator": "GREATER_THAN",
                    "status": "NO_VALUE",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "uncovered_lines",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "violations",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "vulnerabilities",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                },
                {
                    "metric": "wont_fix_issues",
                    "operator": "GREATER_THAN",
                    "value": "0",
                    "status": "OK",
                    "errorThreshold": "9999999"
                }
            ]
        },
        "properties": {
            "sonar.analysis.detectedscm": "git",
            "sonar.analysis.detectedci": "Tekton",
            "sonar.analysis.productNumber": product,
            "sonar.analysis.buildNumber": buildNum,
            "sonar.analysis.cspTaskId": taskId,
            "sonar.analysis.pipelineRunID": runId,
            "sonar.analysis.version": version,
            "sonar.analysis.checkPointNumber": checkPointNum,
            "sonar.analysis.moduleName": moduleName,
            "sonar.analysis.sonarNumber": serverId
        }
    }
    return data


def simulation_sonarqube_webbook(url, jsonStr):
    """
    模拟sonarqube webhook
    :param url: 请求接口地址
    :param data: 请求体json内容
    :return:
    """
    response = requests.post(url=url, json=jsonStr)
    status = response.status_code
    if status != 200:
        raise RuntimeError('请求csp苍穹服务接口状态异常:' + status)
    else:
        return response


def get_csp_record(invoke_url):
    '''
    发起调用csp_record接口请求
    :param invoke_url:调用地址
    :return:
    '''
    response = requests.get(url=invoke_url)
    status = response.status_code
    if status != 200:
        raise RuntimeError('请求csp微服务接口状态异常:'+status)



if __name__ == '__main__':
    #请求URL地址
    url = sys.argv[1]
    product = sys.argv[2]
    buildNum = sys.argv[3]
    runId = sys.argv[4]
    version = sys.argv[5]
    checkPointNum = sys.argv[6]
    moduleName = sys.argv[7]
    serverId = sys.argv[8]
    branch = sys.argv[9]
    taskId = sys.argv[10]
    # 测试数据
    # product = "P000398"
    # buildNum = "202308141426101"
    # runId = "202308141426101"
    # version = "4a227d32f12c0f4565c38ce79910d9d815637f3b"
    # checkPointNum = "CP-00000002"
    # moduleName = "autops-aggbi"
    # serverId = "noJava"
    # branch = "feature_yzj_haichao"
    # taskId = "5"
    # url = "http://172.17.201.20:30025"
    # 请求record记录接口
    #get_csp_record(url+"/code-scan-platform/csp/record?message=finish&taskId="+taskId)
    # 模拟发起soanrqube webhook请求
    json = getZeroJsonToCsp(product, buildNum, runId, version, checkPointNum, moduleName, serverId, branch, taskId)
    response = simulation_sonarqube_webbook(url+"/code-scan-platform/scanData/webHooks", json)
    print(response.text)

