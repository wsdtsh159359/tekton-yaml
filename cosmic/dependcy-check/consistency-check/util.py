import json
import logging
import requests

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def request_post(url, params, headers):
    # logger.info(json.dumps(params))
    resp = requests.post(url, data=json.dumps(params), headers=headers)
    # resp = requests.post(url, data=params, headers={'content-type':'application/json'})
    return resp


def request_post_data(url, data, headers):
    resp = requests.post(url, data=data, headers=headers)
    return resp


def request_get(url):
    resp = requests.get(url)
    return resp


def request_get(url, headers):
    resp = requests.get(url, headers=headers)
    return resp.json()
