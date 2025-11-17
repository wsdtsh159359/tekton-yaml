# -*- coding: UTF-8 -*-

import json
import sys
import re
reload(sys)
sys.setdefaultencoding('utf8')


class SpecFile:
    aql = {}
    target = ""

    def __init__(self, aql, target):
        self.aql = aql
        self.target = target


comment_re = re.compile(
    '(^)?[^\S\n]*/(?:\*(.*?)\*/[^\S\n]*|/[^\n]*)($)?',
    re.DOTALL | re.MULTILINE
)


def find_substring_regex(s, sub):
    """
    使用正则表达式查找子字符串
    """
    pattern = re.compile(sub)
    if pattern.search(s):
        return True
    else:
        return False


def contains_same_substring(str1, str2):
    # 创建一个正则表达式，它将匹配str1中的任何字符序列
    regex_pattern = re.escape(str1)

    # 在str2中搜索是否存在与str1完全相同的子字符串
    return bool(re.search(regex_pattern, str2))


def get_join_str(source):
    '''
      * 过滤到重复的字符串，取交集
      * 过滤*字符串
    :param source: 源数组
    :param target: 目标数据
    :return:
    '''
    target = source[:]
    for i in source:
        if "-" not in i:
            output_err_msg("严重警告:package.json不符合标准,请请使用zip包名称格式：云名称-应用名称！当前错误名称:" + i)
        if i.find('*') != -1:
            output_err_msg("严重警告:package.json不符合标准,请不要使用biz/bos/trd下面使用*字符串，会导致制品库卡死！")
        for j in target:
            if "-" not in j:
                output_err_msg("严重警告:package.json不符合标准,请请使用zip包名称格式：云名称-应用名称！当前错误名称:" + j)
            if i != j:
                print(j)
                i_str = i.split("-")
                j_str = j.split("-")
                key1 = i_str[0] + "-" + i_str[1]
                key2 = j_str[0] + "-" + j_str[1]
                if contains_same_substring(key1, key2):
                    msg = """
！严重警告:因制品库二进制文件无法使用索引，不当操作会导致全库扫描
当前package.json文件内容不合规,注意不要出现重复的，比如有fi-cal-x，fi-cal-xx，写fi-cal即可，否则会导致制品库卡死！
当前不合规关键词1:{}
当前不合规关键词2:{}
                     """.format(i, j)
                    output_err_msg(msg)
                    #target.remove(i)
        else:
            continue
        break
    return target


def output_err_msg(msg):
    print("**********************************")
    raise RuntimeError(msg)
    print("**********************************")


def check_package_json(json_file):
    try:
        json.loads(json_file)
    except Exception as e:
        print("**********************************")
        raise RuntimeError("package.json不符合标准Json格式，有书写错误，请仔细检查！")
        print("**********************************")
    return True


def create_aql(feature_name, repo_path, key_jar_name, download_local_path):
    aql = {'aql': {}}
    aql['aql']['items.find'] = {}
    aql['aql']['items.find']['repo'] = "cosmic-build-dependencies"
    aql['aql']['items.find']['$or'] = []

    for jar_name in key_jar_name:
        ad = {'$and': []}
        path = {'path': {}}
        path['path']['$match'] = feature_name + "/" + repo_path
        path['name'] = {}
        path['name']['$match'] = jar_name + "*.jar"
        ad['$and'].append(path)
        aql['aql']['items.find']['$or'].append(ad)
    aql['target'] = download_local_path
    return aql


def create_unittest_aql(feature_name, repo_path, download_local_path):
    aql = {'aql': {}}
    aql['aql']['items.find'] = {}
    aql['aql']['items.find']['repo'] = "cosmic-build-dependencies"
    aql['aql']['items.find']['$or'] = []
    ad = {'$and': []}
    path = {'path': {}}
    path['path']['$match'] = feature_name + "/" + repo_path
    path['name'] = {}
    path['name']['$match'] = "*.jar"
    ad['$and'].append(path)
    aql['aql']['items.find']['$or'].append(ad)
    aql['target'] = download_local_path
    return aql


def read_json_file(package_json_path, dependcy_repo, down_local_path):
    #  检查json格式是否符合规范
    check_package_json(package_json_path)
    with open(package_json_path) as f:
        content = ''.join(f.readlines())
        match = comment_re.search(content)
        while match:
            content = content[:match.start()] + content[match.end():]
            match = comment_re.search(content)
        dependcy_info = json.loads(content)
    try:
        if 'develop' in dependcy_info:
            lib_info = dependcy_info['develop']
        elif 'hotfix' in dependcy_info:
            lib_info = dependcy_info['hotfix']
        else:
            raise RuntimeError('请按照规范编写package.json文件,仔细检查json文件格式')
    except KeyError as ex:
        print("***********************************")
        print("！请及时修改package.json文件后再执行构建")
        print("！详情请点击:http://datadoc.kingdee.com/web/#/p/169033c6a42bb2e5b4f761fa275c0976,重点看第三点")
        print("***********************************")
    spec = {'files': []}
    isNotNone = False
    if lib_info.has_key('biz'):
        biz_lib_info = get_join_str(lib_info['biz'])
        if len(biz_lib_info) > 0:
            isNotNone = True
            bizPath = down_local_path + "/biz/"
            biz_jars = []
            for biz_lib in biz_lib_info:
                biz_jars.append(biz_lib)
            spec['files'].append(create_aql(dependcy_repo,
                                            "share/{build_type}-build/biz-dev-env/mservice/lib/biz".format(
                                                build_type="biz"), biz_jars, bizPath))
    if lib_info.has_key('bos'):
        bos_lib_info = get_join_str(lib_info['bos'])
        if len(bos_lib_info) > 0:
            isNotNone = True
            bosPath = down_local_path + "/bos/"
            bos_jar = []
            for bos_lib in bos_lib_info:
                bos_jar.append(bos_lib)
            spec['files'].append(
                create_aql(dependcy_repo, "share/{build_type}-build/biz-dev-env/mservice/lib/bos".format(
                    build_type="biz"), bos_jar, bosPath))
    if lib_info.has_key('trd'):
        trd_lib_info = lib_info['trd']
        if len(trd_lib_info) > 0:
            isNotNone = True
            trdPath = down_local_path + "/trd/"
            trd_jar = []
            for trd_lib in trd_lib_info:
                trd_jar.append(trd_lib)
            spec['files'].append(
                create_aql(dependcy_repo, "share/{build_type}-build/biz-dev-env/mservice/lib/trd".format(
                    build_type="biz"), trd_jar, trdPath))
    if lib_info.has_key('unittest'):
        unittest_lib_info = get_join_str(lib_info['unittest'])
        if len(unittest_lib_info) > 0:
            isNotNone = True
            unittestPath = down_local_path + "/unittest/"
            unittest_jar = []
            for unittest_lib in unittest_lib_info:
                unittest_jar.append(unittest_lib)
            spec['files'].append(
                create_aql(dependcy_repo, "share/{build_type}-build/biz-unittest-env/mservice/lib/biz".format(
                    build_type="biz"), unittest_jar, unittestPath))
    if isNotNone is True:
        jsonStr = json.dumps(spec, default=lambda obj: obj.__dict__, sort_keys=True, indent=4)
        with open("downSpec.json", "w") as outfile:
            outfile.write(jsonStr)
        return jsonStr
    else:
        print("***********************************")
        print("！不需要在研依赖，请及时删除package.json文件再执行构建")
        print("! 详情请点击:http://datadoc.kingdee.com/web/#/p/169033c6a42bb2e5b4f761fa275c0976,重点看第三点")
        print("***********************************")
        raise RuntimeError('package.json空值异常')


if __name__ == '__main__':
    # package.json路径
    package_json_path = sys.argv[1]
    # package_json_path = 'package.json'
    down_type = sys.argv[2]
    # down_type = 'develop'
    #print "down_type:" + down_type
    # 依赖库目录
    dependcy_repo = sys.argv[3]
    # dependcy_repo = '/var'

    # 下载到本地的目录
    down_local_path = sys.argv[4]
    # down_local_path = '/var/downLoad'

    print read_json_file(package_json_path, dependcy_repo, down_local_path)