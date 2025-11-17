import argparse
import hashlib
import hmac
import os.path
import sys
import time
from urllib.parse import quote
import uuid

import git
import requests


def get_time_stamp():
    t = time.time()
    time_stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t))
    return time_stamp


def get_uuid():
    c = uuid.uuid4()
    return str(c).replace("-", "")


def hmac_sha256_str_by_key(key, value):
    sha256_hmac = hmac.new(key.encode('utf-8'), value.encode('utf-8'), hashlib.sha256)
    array = sha256_hmac.digest()

    hex_str = ""
    for byte in array:
        hex_item = hex(byte & 0xFF | 0x100)[3:]  # 获取两位的十六进制字符
        hex_str += hex_item
    return hex_str


def get_data_from_cosmic(product_code, app_code):
    secret = 'eEpc2+xV7Qljg/Vaho/93Q=='
    account = '202006031406211933'
    user = '15271881457'
    usertype = "Mobile"
    devops_app = 'pipeline'
    time_stamp = get_time_stamp()
    timestamp = quote(time_stamp)
    print(timestamp)
    params = f"productNumber={product_code}&appNumber={app_code}"
    uuid_random = get_uuid()
    signature = hmac_sha256_str_by_key(secret, params + time_stamp + uuid_random)
    request_url = f'{"https://feature.kingdee.com:1026/devcicd/kapi/app/wo/GetCommitApi"}?appId={devops_app}&user={user}&signatureNonce={uuid_random}&accountId={account}&usertype={usertype}&timestamp={timestamp}&signature={signature}&parameters=productNumber,appNumber&{params}'
    print(request_url)
    res = requests.get(request_url)
    return res


def get_data_from_micro(product_code, app_code):
    request_url = f"http://cicd.kingdee.com:30077/gitlab-dmp-decouple/commit/query?product={product_code}&app={app_code}"
    return requests.get(request_url)


def query(product_code, app_code):
    res = requests.get("")


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--current', default='f690ebcb86f96930645fc7643f0a74657e1e2bd0', type=str)
    parser.add_argument("--local", default='D:\\shell\\hrdt', type=str, )
    parser.add_argument("--product", default='P000398', type=str)
    parser.add_argument("--app", default='hdtc-hrdt', type=str)
    # parser.add_argument("--url", default='http://gitlab.kingdee.com/epm/eb.git', type=str)
    args = parser.parse_args()
    # print(args)
    current = args.current
    local = args.local
    product = args.product
    app = args.app
    # url = args.url
    commit = None
    try:
        response = get_data_from_cosmic(product, app)
        print(response.text)
        commit = response.json().get('data').get('commit')
    except Exception as e:
        '''请求苍穹异常,请求微服务'''
        print("请求苍穹异常")
        try:
            response = get_data_from_micro(product, app)
            print(response.text)
        except:
            print("请求微服务异常")
        else:
            data = response.json().get('data')
            print(data)
            commit = data.get('commit')
            print(commit)
    finally:
        commit = 'f5a18b754ca74965a29d81285141107ad83a1973'
        if commit == None:
            sys.exit(1)

    '''请求苍穹'''

    repo = git.Repo(local)
    # 获取两个提交对象
    old_commit = repo.commit(commit)
    new_commit = repo.commit(current)
    diff = new_commit.diff(old_commit)
    # print(f"======{old_commit.tree.traverse()}")
    old_tree = {}
    for item in old_commit.tree.traverse():
        if item.path.endswith(".sql"):
            file_path = item.path
            basename = os.path.basename(file_path)
            old_tree[basename] = file_path
            with open('old.txt', 'a') as file:
                file.write(item.path + "\n")

    new_tree = {}
    for item in new_commit.tree.traverse():
        if item.path.endswith(".sql"):
            file_path = item.path
            basename = os.path.basename(file_path)
            new_tree[basename] = file_path
            with open('new.txt', 'a') as file:
                file.write(item.path + "\n")

    # 获取两个提交之间的差异
    # diff = commit1.diff(commit2)
    for diff_item in diff:
        # 获取文件路径
        file_path = diff_item.a_path
        if not file_path.upper().endswith(".SQL"):
            continue
        basename = os.path.basename(file_path)
        if diff_item.deleted_file:
            print(f"删除文件:{basename}，类型：{diff_item.change_type}")
            continue
        elif diff_item.new_file:
            print(f"新增文件:{basename}，类型：{diff_item.change_type}")
            if basename in old_tree.keys():
                print(old_tree[basename])
                print(f"新增文件:{basename:}命名与历史文件名称重复")
        elif diff_item.renamed_file:
            print(f"重命名文件:{basename}，类型：{diff_item.change_type}")
            if basename in old_tree:
                print(f"存在重命名文件:{basename}")
        elif diff_item.copied_file:
            print(f"复制文件:{basename}，类型：{diff_item.change_type}")
            content = str(diff_item.a_blob.data_stream.read(), 'utf-8')
            if "drop" in content.lower:
                print(f"文件:{diff_item.a_path} 包含drop关键字")
        else:
            print(f"变更文件:{basename}，类型：{diff_item.change_type}")
            # print(f"{diff_item.change_type}")
            content = str(diff_item.a_blob.data_stream.read(), "utf-8")
            print(f"差异内容：\n{content}")
            if "drop" in content.lower():
                print(f"文件:{diff_item.a_path} 包含drop关键字")
