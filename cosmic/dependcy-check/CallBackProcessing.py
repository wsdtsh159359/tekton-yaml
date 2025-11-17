import os
import sys
from AccessToCosmic import AccessToDevOps


path = sys.argv[1]
url = sys.argv[2]
accountId = sys.argv[3]
tenantid = sys.argv[4]
appId = sys.argv[5]
appSecuret = sys.argv[6]
user = sys.argv[7]
scan_task_pk_value = sys.argv[8]
report_number = sys.argv[9]
user_id = sys.argv[10]

access_to_cosmic = AccessToDevOps(url, accountId, tenantid, appId, appSecuret, user)
appToken = access_to_cosmic.get_app_token()
accessToken = access_to_cosmic.get_access_token(appToken)

try:
    art_info_json = access_to_cosmic.get_scan_art_info(accessToken['accessToken'], scan_task_pk_value, report_number)
finally:
    access_to_cosmic.logout_cosmic(accessToken['accessToken'])

print(art_info_json)
for key, value in art_info_json.items():
    os.system('cp {}/{}/{} ./'.format(path, value, key))

access_to_cosmic = AccessToDevOps(url, accountId, tenantid, appId, appSecuret, user)
appToken = access_to_cosmic.get_app_token()
accessToken = access_to_cosmic.get_access_token(appToken)
try:
    access_to_cosmic.post_create_task(accessToken['accessToken'], scan_task_pk_value, report_number,user_id,art_info_json)
finally:
    access_to_cosmic.logout_cosmic(accessToken['accessToken'])


