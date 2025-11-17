import json
import os
import sys
import hashlib
from AccessToCosmic import AccessToDevOps
from DependencyCheckResult import DependencyCheckResult, Vulnerability


def read_json(repo_path):
    dependency_check_list = []
    # 设置以utf-8解码模式读取文件，encoding参数必须设置，否则默认以gbk模式读取文件，当文件中包含中文时，会报错
    with open('result/dependency-check-report.json') as load_f:
        load_dict = json.loads(load_f.read())

        dependencise = load_dict['dependencies']
        for dependency in dependencise:
            dependency_check_result = DependencyCheckResult()
            # 扫描的文件名
            file_name = dependency['fileName']
            # 扫描的文件名
            if 'md5' in dependency:
                md5 = dependency['md5']
            # 扫描文件路径
            file_path = dependency['filePath']
            # 排除jar包中的扫描内容
            if '.jar (shaded:' not in file_name:
                dependency_check_result.fileName = file_name
                dependency_check_result.filePath = file_path
                dependency_check_result.md5 = md5
                if '.zip:' in file_name or '.jar: ' in file_name:
                    print('file_name' + file_name)
                    filename_array = file_name.split(':')
                    print(filename_array)
                    real_name = filename_array[0]
                    print('real_name' + real_name)
                    with open(os.path.join(repo_path, real_name), 'rb') as fp:
                        data = fp.read()
                    file_md5 = hashlib.md5(data).hexdigest()
                    dependency_check_result.md5 = file_md5
                # 判断是否检查出漏洞
                if 'vulnerabilities' in dependency:
                    dependency_check_result.checkSafe = False
                    dependency_check_result.vulnerabilityList = []
                    # 漏洞详情
                    vulnerabilities = dependency['vulnerabilities']
                    for vulnerability in vulnerabilities:
                        vulnerability_result = Vulnerability()
                        # 漏洞名称（CVE或RETIREJS的名称）
                        vulnerability_name = vulnerability['name']
                        vulnerability_result.vulnerabilityName = vulnerability_name

                        # 扫描来源是NVD还是RETIREJS
                        vulnerability_type = vulnerability['source']
                        vulnerability_result.vulnerabilityType = vulnerability_type

                        # 获取CWE
                        if 'cwes' in vulnerability:
                            vulnerability_cwes = vulnerability['cwes']
                            vulnerability_result.vulnerabilityCwes = vulnerability_cwes

                        # 获取cvssv2的值
                        if 'cvssv2' in vulnerability:
                            cvssv2 = vulnerability['cvssv2']
                            score = cvssv2['score']
                            severity = cvssv2['severity']
                            vulnerability_result.cvssv2Score = score
                            vulnerability_result.cvssv2Severity = severity
                            dependency_check_result.score = score
                            dependency_check_result.severity = severity

                        # 获取cvssv3的值
                        if 'cvssv3' in vulnerability:
                            cvssv3 = vulnerability['cvssv3']
                            base_score = cvssv3['baseScore']
                            base_severity = cvssv3['baseSeverity']
                            vulnerability_result.cvssv3BaseScore = base_score
                            vulnerability_result.cvssv3BaseSeverity = base_severity
                            dependency_check_result.score = base_score
                            dependency_check_result.severity = base_severity

                        # 如果是NVD的扫描来源可以获取对应第一条cpe
                        if vulnerability_type == 'NVD':
                            vulnerable_software = vulnerability['vulnerableSoftware']
                            if vulnerable_software is not None and len(vulnerable_software) > 0:
                                vulnerable_doftware_cpe_first_id = vulnerable_software[0]
                                vulnerability_result.vulnerableSoftwareCpeFirstId = \
                                    vulnerable_doftware_cpe_first_id['software']['id']
                        dependency_check_result.vulnerabilityList.append(vulnerability_result)

                else:
                    dependency_check_result.checkSafe = True
                dependency_check_list.append(dependency_check_result)
        for dependency in dependencise:
            if 'relatedDependencies' in dependency:
                related_dependencies = dependency['relatedDependencies']
                for related_dependency in related_dependencies:
                    is_exist = False
                    for recorded in dependency_check_list:
                        if recorded.fileName == related_dependency['fileName']:
                            is_exist = True
                    if not is_exist:
                        if '.jar (shaded:' not in related_dependency['fileName']:
                            related_dependencies_result = DependencyCheckResult()
                            related_dependencies_result.fileName = related_dependency['fileName']
                            related_dependencies_result.filePath = related_dependency['filePath']
                            related_dependencies_result.md5 = related_dependency['md5']
                            if '.zip:' in related_dependency['fileName'] or '.jar:' in related_dependency['fileName']:
                                filename_array = related_dependency['fileName'].split(':')
                                real_name = filename_array[0]
                                with open(os.path.join(repo_path, real_name), 'rb') as fp:
                                    data = fp.read()
                                file_md5 = hashlib.md5(data).hexdigest()
                                related_dependencies_result.md5 = file_md5
                            related_dependencies_result.checkSafe = True
                            dependency_check_list.append(related_dependencies_result)
    return dependency_check_list


url = sys.argv[1]
accountId = sys.argv[2]
tenantid = sys.argv[3]
appId = sys.argv[4]
appSecuret = sys.argv[5]
user = sys.argv[6]
scan_task_pk_value = sys.argv[7]
report_number = sys.argv[8]

path = '/workspace/script-repo/{}/repo'.format(report_number)
result = read_json(path)
result_json = json.dumps(result, default=lambda o: o.__dict__, sort_keys=True, indent=4)
result_json_load = json.loads(result_json)
access_to_cosmic = AccessToDevOps(url, accountId, tenantid, appId, appSecuret, user)
appToken = access_to_cosmic.get_app_token()
accessToken = access_to_cosmic.get_access_token(appToken)
try:
    access_to_cosmic.report_result(accessToken['accessToken'], result_json_load, scan_task_pk_value, report_number)
finally:
    access_to_cosmic.logout_cosmic(accessToken['accessToken'])
