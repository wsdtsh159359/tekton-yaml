#!/bin/bash
set -e
# 代码模块名称
module_name=$1
# 当前文件路径
current_dir=$2
# 打包类型：all/app/dm
appType=$3
echo "当前打包类型${appType}"
# 分支名
branch=$6

# 第三方包路径
trdlib=/home/jenkins/trd
# boslib
boslib=/home/jenkins/bos
# 业务构建包
bizlib=/home/jenkins/biz


# 镜像版本
build_image=$8
# 构建号
build_num=$9
#commitId
commitId=${10}

cloud_name=${11}
app_name=${12}
scm_url=${13}
user_name=${14}

# 循环创建不存在的文件目录
function do_loop_mkdir(){
for i in $* ;
do
    if [[ ! -d $i ]]; then
        mkdir -p $i
    fi
done
}

# 修改工程父级config.gadle文件，将引包地址改为当前机器的jar包仓库地址
function update_parrent_gradle_config(){
    local_code_path=$1
    find ${local_code_path} -name "config.gradle" -type f |xargs sed -i 's#^[ \t]*trd[ \t]*:.*[ \t]*$#    trd:'\'$trdlib\'',#g'
    find ${local_code_path} -name "config.gradle" -type f |xargs sed -i 's#^[ \t]*boscorelib[ \t]*:.*[ \t]*$#    boscorelib:'\'$boslib\'',#g'
    find ${local_code_path} -name "config.gradle" -type f |xargs sed -i 's#^[ \t]*bos[ \t]*:.*[ \t]*$#    bos:'\'$boslib\'',#g'
    find ${local_code_path} -name "config.gradle" -type f |xargs sed -i 's#^[ \t]*outputdir[ \t]*:.*[ \t]*$#    outputdir:'\'$jar_path\''#g'
    find ${local_code_path} -name "config.gradle" -type f |xargs sed -i 's#^[ \t]*currentapp[ \t]*:.*[ \t]*$#    currentapp:'\'$jar_path\'',#g'
    find ${local_code_path} -name "config.gradle" -type f |xargs sed -i 's#^[ \t]*qing_trd[ \t]*:.*[ \t]*$#    qing_trd:'\'$trdlib\'',#g'
    find ${local_code_path} -name "config.gradle" -type f |xargs sed -i 's#^[ \t]*biz[ \t]*:.*[ \t]*$#    biz:'\'$bizlib\'',#g'
    # find ${local_code_path} -name "config.gradle" -type f |xargs sed -i 's#^[ \t]*unittest[ \t]*:.*[ \t]*$#    unittest:'\'$unittestlib\'',#g'
}

# 修改子模块工程build.gadle文件，将引包地址改为当前机器的jar包仓库地址
function update_child_gradle_config(){
    local_code_path=$1
    find ${local_code_path} -name "build.gradle"  -type f |xargs sed -i 's#^[ \t]*def[ \t]*trd[ \t]*=.*[ \t]*$#    def trd='\'$trdlib\''#g'
    find ${local_code_path} -name "build.gradle"  -type f |xargs sed -i 's#^[ \t]*def[ \t]*boscorelib[ \t]*=.*[ \t]*$#    def boscorelib='\'$boslib\''#g'
    find ${local_code_path} -name "build.gradle"  -type f |xargs sed -i 's#^[ \t]*def[ \t]*bos[ \t]*=.*[ \t]*$#    def bos='\'$boslib\''#g'
    find ${local_code_path} -name "build.gradle"  -type f |xargs sed -i 's#^[ \t]*def[ \t]*outputdir[ \t]*=.*[ \t]*$#    def outputdir='\'$jar_path\''#g'
    find ${local_code_path} -name "build.gradle"  -type f |xargs sed -i 's#^[ \t]*def[ \t]*currentapp[ \t]*=.*[ \t]*$#    def currentapp='\'$jar_path\''#g'
    find ${local_code_path} -name "build.gradle"  -type f |xargs sed -i 's#^[ \t]*def[ \t]*qing_trd[ \t]*=.*[ \t]*$#    def qing_trd='\'$trdlib\''#g'
    find ${local_code_path} -name "build.gradle"  -type f |xargs sed -i 's#^[ \t]*def[ \t]*biz[ \t]*=.*[ \t]*$#    def biz='\'$bizlib\''#g'
    # find ${local_code_path} -name "build.gradle"  -type f |xargs sed -i 's#^[ \t]*def[ \t]*unittest[ \t]*=.*[ \t]*$#    def unittest='\'$unittestlib\''#g'
}



# 开始执行编译
echo ${current_dir}
if [ -d "${current_dir}/code" ]; then
set -e
echo "code编译"
build="${current_dir}/code/build"
do_loop_mkdir "${build}"
# 构建出的jar包路径
jar_path="${build}/${module_name}/jar"
do_loop_mkdir "${jar_path}"
# 构建出来的resource包路径
resource_path="${build}/resource"
do_loop_mkdir "${resource_path}"

appType="app"
# 修改工程父级config.gadle文件及子模块build.gradle，将引包地址 改为当前机器的jar包仓库地址
update_parrent_gradle_config "${current_dir}"
update_child_gradle_config "${current_dir}"


# build时间戳
build_date_stamp=$(date '+%Y-%m-%d %H:%M:%S')
# 获取gradle版本信息
chmod a+x /usr/local/bin/gradle
gradle_version=$(gradle -v |sed -n '3p')
# 需要执行的所有gadle文件
gradle_files=($(find ${current_dir}/code -type f -name "build.gradle" | awk BEGIN{RS=EOF}'{gsub(/\n/," ");print}'))
for gradlefile in ${gradle_files[*]};
do
# 追加空字符串到gadle编译文件末尾
echo "  " >> ${gradlefile}
jar_name=$(basename $(dirname ${gradlefile}))
if [[ $branch == hotfix_* ]] || [[ $branch == release ]]; then
# 给工程文件添加编译时间和版本编号
cat << EOF >> ${gradlefile}
    jar {
        manifest {
            attributes 'jarId':'${jar_name}.${branch}.${build_num}'
            attributes 'Release':'baselineV6.0'
            attributes 'Builddate':'${build_date_stamp}'
            attributes 'Branch':'${branch}'
            attributes 'BuildTool':'${gradle_version}'
            attributes 'BuildJDK':'1.8.0_121'
            attributes 'BuildImage':'${build_image}'
            attributes 'BuildNum':'${build_num}'
            attributes 'CommitId':'${commitId}'
            attributes 'CloudName':'${cloud_name}'
            attributes 'AppName':'${app_name}'
            attributes 'ProjectName':'${cloud_name}-${app_name}'
        }
    }
EOF
else
# 给工程文件添加编译时间和版本编号
cat << EOF >> ${gradlefile}
    jar {
        manifest {
            attributes 'jarId':'${jar_name}.${branch}.${build_num}'
            attributes 'Branch':'${branch}'
            attributes 'Builddate':'${build_date_stamp}'
            attributes 'BuildTool':'${gradle_version}'
            attributes 'BuildJDK':'1.8.0_121'
            attributes 'BuildImage':'${build_image}'
            attributes 'BuildNum':'${build_num}'
            attributes 'CommitId':'${commitId}'
            attributes 'CloudName':'${cloud_name}'
            attributes 'AppName':'${app_name}'
            attributes 'ProjectName':'${cloud_name}-${app_name}'
            attributes 'ScmUrl':'${scm_url}'
            attributes 'UserName':'${user_name}'
        }
    }
EOF
fi
done



cd "${current_dir}/code/${module_name}-all"
/usr/local/bin/gradle  --no-daemon buildAndDeployToLocalLib1

# 删除带resource的jar包
cd "${jar_path}"
echo "查看编译构建后的jar文件"
ls -a
# 将带源码的jar移走，防止zip中包含
echo "移动带源码的jar"
mv  *sources.jar $resource_path|true
echo "查看待打包的jar目录"
cd "${jar_path}"
ls -a
echo "复制jar到目录"
cp -f * "${boslib}"
# set +e
fi


# datamodel_path="${current_dir}/datamodel/devops/1.5/devops_demo"
# 工具包路径
apppkg_tool=$4
# 元数据路径
datamodel_path=$5
echo "当前元数据路径:${datamodel_path}"
if [ -d "${datamodel_path}" ]; then

datamodel_version="$datamodel_path/1.5/main"
for file in `ls $datamodel_version`
do
do_loop_mkdir "$datamodel_version/$file/metadata"
do_loop_mkdir "$datamodel_version/$file/dbschema"
do_loop_mkdir "$datamodel_version/$file/preinsdata/xml"
done
fi

# sql.version
buildappnumber=$7

outputdir="${current_dir}/zip"
do_loop_mkdir "${outputdir}"
need_package=${15}
