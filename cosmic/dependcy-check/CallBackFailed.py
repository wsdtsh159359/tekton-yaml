import sys
from AccessToCosmic import AccessToDevOps
url = sys.argv[1]
accountId = sys.argv[2]
tenantid = sys.argv[3]
appId = sys.argv[4]
appSecuret = sys.argv[5]
user = sys.argv[6]
scan_task_pk_value = sys.argv[7]
report_number = sys.argv[8]

access_to_cosmic = AccessToDevOps(url, accountId, tenantid, appId, appSecuret, user)
appToken = access_to_cosmic.get_app_token()
accessToken = access_to_cosmic.get_access_token(appToken)
try:
    access_to_cosmic.post_error_task(accessToken['accessToken'], scan_task_pk_value, report_number)
finally:
    access_to_cosmic.logout_cosmic(accessToken['accessToken'])
