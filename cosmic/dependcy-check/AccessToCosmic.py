from json.decoder import JSONDecodeError
import logging
from util import request_post, request_get


class AccessToDevOps:
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)

    def __init__(self, url, accountId, tenantid, appId, appSecuret, user):
        self.url = url
        self.accountId = accountId
        self.tenantid = tenantid
        self.appId = appId
        self.appSecuret = appSecuret
        self.user = user

    def get_app_token(self):
        url = '{}/api/getAppToken.do'.format(self.url)
        params = {
            "appId": self.appId,
            "appSecuret": self.appSecuret,
            "tenantid": self.tenantid,
            "accountId": self.accountId,
            "language": "zh_CN"
        }
        response = {}
        try:
            response = request_post(url, params, None).json()
        except JSONDecodeError:
            self.logger.error('获取json异常，请联系环境运维检查环境可用性，联系CICD工程部检查获取apptoken脚本的准确性')
        self.logger.info(response)
        if response['state'] == 'success':
            data = response['data']
            return data['app_token']
        else:
            self.logger.info('apptoken获取异常')
            exit(1)

    def get_access_token(self, app_token):
        url = '{}/api/login.do'.format(self.url)
        self.logger.info(url + self.tenantid + self.accountId + app_token)
        params = {
            "user": self.user,
            "apptoken": app_token,
            "tenantid": self.tenantid,
            "accountId": self.accountId
        }
        response = request_post(url, params, None)
        resJson = response.json()
        self.logger.info(resJson)
        if resJson['state'] == 'success':
            data = resJson['data']
            return {
                'accessToken': data['access_token']
            }
        else:
            return ''

    def get_scan_art_info(self, access_token, scan_task_pk_value, report_number):
        url = '{}/kapi/app/dcs/scanArtInfo?pkValue={}&reportNumber{}'.format(self.url, scan_task_pk_value,
                                                                             report_number)
        self.logger.info('开始获取扫描的制品信息')
        headers = {'content-type': 'application/json', 'accesstoken': '{}'.format(access_token)}

        url_response = request_get(url, headers)
        # url_response_json = url_response.json()
        self.logger.info('扫描的制品信息接口返回信息为:{}'.format(url_response))
        if str(url_response['success']).lower() == 'true':
            return url_response['data']
        else:
            self.logger.error(url)
            self.logger.error(url_response)
            self.logger.error('初始化报告异常')
            exit(1)

    def post_create_task(self, access_token, scan_task_pk_value, report_number, user_id, art_info_json):
        url = '{}/kapi/app/dcs/createScanReport'.format(self.url)
        self.logger.info('开始进行扫描报告初始化')
        params = {
            "scanTaskPkValue": scan_task_pk_value,
            "reportNumber": report_number,
            "userId": user_id,
            "artInfos": art_info_json
        }
        headers = {'content-type': 'application/json', 'accesstoken': '{}'.format(access_token)}

        url_response = request_post(url, params, headers)
        url_response_json = url_response.json()
        self.logger.info('创建接口返回信息为:{}'.format(url_response.json()))
        if str(url_response_json['success']).lower() == 'true':
            return url_response_json['data']
        else:
            self.logger.error(url)
            self.logger.error(url_response_json)
            self.logger.error('初始化报告异常')
            exit(1)

    def post_error_task(self, access_token, scan_task_pk_value, report_number):
        url = '{}/kapi/app/dcs/errorScanReport'.format(self.url)
        self.logger.info('开始进行扫描报告初始化')
        params = {
            "scanTaskPkValue": scan_task_pk_value,
            "reportNumber": report_number
        }
        headers = {'content-type': 'application/json', 'accesstoken': '{}'.format(access_token)}

        url_response = request_post(url, params, headers)
        url_response_json = url_response.json()
        self.logger.info('创建接口返回信息为:{}'.format(url_response.json()))
        if str(url_response_json['success']).lower() == 'true':
            return url_response_json['data']
        else:
            self.logger.error(url)
            self.logger.error(url_response_json)
            self.logger.error('初始化报告异常')
            exit(1)

    def report_result(self, access_token, json, scan_task_pk_value, report_number):
        url = '{}/kapi/app/dcs/resultReport'.format(self.url)
        self.logger.info('开始上报报告')
        params = {
            "reportNumber": report_number,
            "scanTaskPkValue": scan_task_pk_value,
            "dependencyCheckResultList": json
        }
        headers = {'content-type': 'application/json', 'accesstoken': '{}'.format(access_token)}
        self.logger.info('dependencyCheckResultList:{}'.format(json))
        url_response = request_post(url, params, headers)
        url_response_json = url_response.json()
        self.logger.info('上报结果接口返回信息为:{}'.format(url_response.json()))
        if str(url_response_json['success']).lower() == 'true':
            return url_response_json['data']
        else:
            self.logger.error(url)
            self.logger.error(url_response_json)
            self.logger.error('上报报告异常')
            exit(1)

    def logout_cosmic(self, access_token):
        url = '{}/api/logout.do'.format(self.url)
        self.logger.info(access_token)
        self.logger.info('---------------------')
        params = {
            "access_token": access_token
        }
        headers = {'content-type': 'application/json', 'access_token': '{}'.format(access_token)}
        url_response = request_post(url, params, headers)
        url_response_json = url_response.json()
        self.logger.info(url_response.json())
        if str(url_response_json['state']).lower() == 'success':
            return url_response_json['data']
        else:
            self.logger.error(url)
            self.logger.error(url_response_json)
            self.logger.error('退出异常')
            exit(1)
