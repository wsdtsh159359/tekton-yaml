import sys
from AccessToCosmic import AccessToDevOps
import json
import os
from ArtifactReport import ArtifactReport
from ConsistenceResult import ConsistenceResult
from UploadReport import UploadReport
from UploadCSP import UploadCSP

file_path = sys.argv[1]
url = sys.argv[2]
accountId = sys.argv[3]
tenantid = sys.argv[4]
appId = sys.argv[5]
appSecuret = sys.argv[6]
user = sys.argv[7]
recordId = sys.argv[8]

access_to_cosmic = AccessToDevOps(url, accountId, tenantid, appId, appSecuret, user)
appToken = access_to_cosmic.get_app_token()
accessToken = access_to_cosmic.get_access_token(appToken)
try:
    art_info_json = access_to_cosmic.get_art_report(accessToken['accessToken'])
finally:
    access_to_cosmic.logout_cosmic(accessToken['accessToken'])

artifactReportArray = []
artifactNameArray = []

allDependencyList = set()
vulDependencyList = set()
unknownDependencyList = set()

totalProjectJarNum = 0
totalDependencyJarNum = 0
vulNum = 0
unKnownNum = 0
criticalNum = 0
highNum = 0
mediumNum = 0
lowNum = 0

upload_consistence_list = []

data = art_info_json
artifact_report_vo_list = data['artifactReportVoList']
for dependency in artifact_report_vo_list:
    artifactReport = ArtifactReport()
    artifactReport.artifactName = dependency['artifactName']
    artifactReport.status = dependency['status']
    artifactReport.md5 = dependency['md5']
    artifactReport.criticalVulNum = dependency['criticalVulNum']
    artifactReport.mediumVulNum = dependency['mediumVulNum']
    artifactReport.highVulNum = dependency['highVulNum']
    artifactReport.lowVulNum = dependency['lowVulNum']
    artifactReportArray.append(artifactReport)
    artifactNameArray.append(artifactReport.artifactName)

for root, dirs, files in os.walk(file_path):  # 遍历file_path下所有的子目录及文件
    for file in files:  # 遍历当前路径下所有非目录子文件
        if file.endswith(".json"):
            InputPath = open(file_path + file, encoding="utf-8")
            # 设置以utf-8解码模式读取文件，encoding参数必须设置，否则默认以gbk模式读取文件，当文件中包含中文时，会报错
            temp = json.load(InputPath)  # json格式数据转换为python字典类型
            projectName = temp["projectName"]
            totalProjectJarNum += 1
            trdLibs = temp["trdLibs"]
            for trdlib in trdLibs:
                allDependencyList.add(trdlib['jar'])
                if artifactNameArray.__contains__(trdlib['jar']):
                    var = artifactReportArray[artifactNameArray.index(trdlib['jar'])]
                    consistence_result = ConsistenceResult()
                    consistence_result.jarName = projectName
                    consistence_result.dependencyName = trdlib["jar"]
                    consistence_result.status = var.status
                    consistence_result.criticalNum = var.criticalVulNum
                    consistence_result.highNum = var.highVulNum
                    consistence_result.mediumNum = var.mediumVulNum
                    consistence_result.lowNum = var.lowVulNum
                    upload_consistence_list.append(consistence_result)
                    vulDependencyList.add(var)
                else:
                    consistence_result = ConsistenceResult()
                    consistence_result.jarName = projectName
                    consistence_result.dependencyName = trdlib["jar"]
                    consistence_result.status = 'unknown'
                    upload_consistence_list.append(consistence_result)
                    unknownDependencyList.add(trdlib["jar"])

totalDependencyJarNum = len(allDependencyList)
print(allDependencyList)
unKnownNum = len(unknownDependencyList)
for vul in vulDependencyList:
    criticalNum += vul.criticalVulNum
    highNum += vul.highVulNum
    mediumNum += vul.mediumVulNum
    lowNum += vul.lowVulNum

vulNum = criticalNum + highNum + mediumNum + lowNum

upload = UploadReport()
upload.issues = upload_consistence_list
upload.totalProjectJarNum = totalProjectJarNum
upload.totalDependencyJarNum = totalDependencyJarNum
upload.vulNum = vulNum
upload.unKnownNum = unKnownNum
upload.criticalNum = criticalNum
upload.highNum = highNum
upload.mediumNum = mediumNum
upload.lowNum = lowNum

uploadcsp = UploadCSP()
uploadcsp.issues = upload.issues
uploadcsp.recordId = recordId

vulList = []
totalProjectJarNumMap = {"key": "consistency_totalProjectJarNum", "value": totalProjectJarNum}
totalDependencyJarNumMap = {"key": "consistency_totalDependencyJarNum", "value": totalDependencyJarNum}
vulNumMap = {"key": "consistency_vulNum", "value": int(vulNum)}
unKnownNumMap = {"key": "consistency_unKnownNum", "value": unKnownNum}
criticalNumMap = {"key": "consistency_criticalNum", "value": criticalNum}
highNumMap = {"key": "consistency_highNum", "value": highNum}
mediumNumMap = {"key": "consistency_mediumNum", "value": mediumNum}
lowNumMap = {"key": "consistency_lowNum", "value": lowNum}

vulList.append(totalProjectJarNumMap)
vulList.append(totalDependencyJarNumMap)
vulList.append(vulNumMap)
vulList.append(unKnownNumMap)
vulList.append(criticalNumMap)
vulList.append(highNumMap)
vulList.append(mediumNumMap)
vulList.append(lowNumMap)
uploadcsp.reportFields = vulList

result_json = json.dumps(uploadcsp, default=lambda o: o.__dict__, sort_keys=True, indent=4)

access_to_cosmic = AccessToDevOps(url, accountId, tenantid, appId, appSecuret, user)
appToken = access_to_cosmic.get_app_token()
accessToken = access_to_cosmic.get_access_token(appToken)
# print(result_json)
try:
    art_info_json = access_to_cosmic.post_upload_issues(accessToken['accessToken'], result_json)
finally:
    access_to_cosmic.logout_cosmic(accessToken['accessToken'])
