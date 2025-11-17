# -*- coding: UTF-8 -*-

import json
import sys
import re


class SpecFile:
    pattern = ""
    target = ""
    flat = ""

    def __init__(self, pattern, target,flat):
        self.pattern = pattern
        self.target = target
        self.flat = flat


comment_re = re.compile(
    '(^)?[^\S\n]*/(?:\*(.*?)\*/[^\S\n]*|/[^\n]*)($)?',
    re.DOTALL | re.MULTILINE
)

def read_json_file(json_path, branch_type, featureName, down_local_path):
    """
    读取package.json文件，生成制品库拉取schema
    :param json_path:  苍穹星瀚工程package.json路径
    :param branch_type:  分支类型，主要是区分在研和hotfix
    :param featureName: feature名称，用来区别下载依赖包的路径
    :param down_local_path 下载到本地的jar包的路径
    :return:
    """

    with open(json_path) as f:
        content = ''.join(f.readlines())
        match = comment_re.search(content)
        while match:
            content = content[:match.start()] + content[match.end():]
            match = comment_re.search(content)
        dependcy_info = json.loads(content)

    lib_info = dependcy_info[branch_type]

    up_down_spec = []
    dic = {}
    if lib_info.has_key('biz'):
        biz_lib_info = lib_info['biz']
        if len(biz_lib_info)>0:
            bizPath = down_local_path+"/biz/"
            for biz_lib in biz_lib_info:
                spec=SpecFile("cosmic-build-dependencies/{featureName}/share/biz-build/biz-dev-env/mservice/lib/biz/{biz}*.jar".format(featureName=featureName,biz=biz_lib),bizPath , "true")
                up_down_spec.append(spec)
    if lib_info.has_key('bos'):
        bos_lib_info = lib_info['bos']
        if len(bos_lib_info)>0:
            bosPath= down_local_path+"/bos/"
            for bos_lib in bos_lib_info:
                spec=SpecFile("cosmic-build-dependencies/{featureName}/share/biz-build/biz-dev-env/mservice/lib/bos/{bos}*.jar".format(featureName=featureName,bos=bos_lib),bosPath , "true")
                up_down_spec.append(spec)
    if lib_info.has_key('trd'):
        trd_lib_info = lib_info['trd']
        if len(trd_lib_info)>0:
            trdPath = down_local_path+"/trd/"
            for trd_lib in trd_lib_info:
                spec=SpecFile("cosmic-build-dependencies/{featureName}/share/biz-build/biz-dev-env/mservice/lib/trd/{trd}*.jar".format(featureName=featureName,trd=trd_lib),trdPath , "true")
                up_down_spec.append(spec)
    #if lib_info.has_key('hasUnittestDependency'):
    #    has_unittest=lib_info['hasUnittestDependency']
    #    unitPath = down_local_path+ "/unittest/"
    #    spec=SpecFile("cosmic-build-dependencies/{featureName}/share/biz-build/biz-unittest-env/mservice/lib/biz/*.jar".format(featureName=featureName), unitPath, "true")
    #    up_down_spec.append(spec)
    dic["files"] = up_down_spec
    jsonStr = json.dumps(dic,default = lambda obj: obj.__dict__ ,sort_keys=True,indent=4)
    with open("downSpec.json", "w") as outfile:
        outfile.write(jsonStr)
    return jsonStr







if __name__ == '__main__':
    # package.json路径
    package_json_path = sys.argv[1]
    print "package_json_path:"+package_json_path
    # 下载类型：主要是develop在研及hotfix历史的区别
    down_type = sys.argv[2]
    print "down_type:"+down_type
    # 依赖库目录
    dependcy_repo = sys.argv[3]
    print "dependcy_repo:"+dependcy_repo
    # 下载到本地的目录
    down_local_path = sys.argv[4]
    print "down_local_path:"+down_local_path
    print read_json_file(package_json_path, down_type,dependcy_repo,down_local_path)
    # "package.json", "develop","feature_sit","/var"



