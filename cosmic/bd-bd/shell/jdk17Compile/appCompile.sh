#!/bin/bash
set -e
echo "执行shell"
# 代码模块名称
module_name=$1
# 当前文件路径
current_dir=$2
# 是否需要打包
need_package=$3
# 分支名
branch=$6

# 第三方包路径
trdlib=/home/jenkins/trd
# boslib
boslib=/home/jenkins/bos
# 业务构建包
bizlib=/home/jenkins/biz


appType=""

# 镜像版本
build_image=$8
# 构建号
build_num=$9
#commitId
commitId=${10}
arr=(${module_name//-/ })
cloud_name=${arr[0]}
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
    # find ${local_code_path} -name "config.gradle" -type f |xargs sed -i 's#^[ \t]*qing_trd[ \t]*:.*[ \t]*$#    qing_trd:'\'$qing_trd\'',#g'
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
    # find ${local_code_path} -name "build.gradle"  -type f |xargs sed -i 's#^[ \t]*def[ \t]*qing_trd[ \t]*=.*[ \t]*$#    def qing_trd='\'$qing_trd\''#g'
    find ${local_code_path} -name "build.gradle"  -type f |xargs sed -i 's#^[ \t]*def[ \t]*biz[ \t]*=.*[ \t]*$#    def biz='\'$bizlib\''#g'
    # find ${local_code_path} -name "build.gradle"  -type f |xargs sed -i 's#^[ \t]*def[ \t]*unittest[ \t]*=.*[ \t]*$#    def unittest='\'$unittestlib\''#g'
}

# 开始执行编译
ls "${current_dir}"
echo ${current_dir}
if [ -d "${current_dir}/code" ]; then
set -e
echo "code编译"
build="${current_dir}/code/build"

jar_path="${build}/${module_name}/jar"
# do_loop_mkdir "${jar_path}"
appType="app"
# 修改工程父级config.gadle文件及子模块build.gradle，将引包地址 改为当前机器的jar包仓库地址
update_parrent_gradle_config "${current_dir}"
update_child_gradle_config "${current_dir}"


# build时间戳
build_date_stamp=$(date '+%Y-%m-%d %H:%M:%S')
# 获取gradle版本信息
chmod a+x /usr/local/bin/gradle
gradle_version=$(gradle -v |sed -n '3p')
echo $gradle_version
# 需要执行的所有gadle文件
gradle_files=($(find ${current_dir}/code -type f -name "build.gradle" | awk BEGIN{RS=EOF}'{gsub(/\n/," ");print}'))
for gradlefile in ${gradle_files[*]};
do
# 追加空字符串到gadle编译文件末尾
echo "  " >> ${gradlefile}
jar_name=$(basename $(dirname ${gradlefile}))
if [[ $branch == hotfix_* ]] || [[ $branch == release ]] || [[ $branch == patch ]]; then
# 给工程文件添加编译时间和版本编号
cat << EOF >> ${gradlefile}
    jar {
        manifest {
            attributes 'jarId':'${jar_name}.${branch}.${build_num}'
            attributes 'Release':'baselineV7.0'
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

export JAVA_HOME=/usr/local/jdk17
export PATH=$JAVA_HOME/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:$GRADLE_HOME/bin
echo "当前java版本"
java -version
echo "当前gradle版本"
$GRADLE_HOME/bin/gradle -v

ls ${current_dir}/code/
echo "开始编译子工程"
for code_dir in $(ls ${current_dir}/code/)
do
    # if [[ -d "${current_dir}/code/${code_dir}"]; then
        if [ "$code_dir" != "config.gradle" ]&&[ "$code_dir" != "package.json" ]; then
            echo "开始编译子工程：$code_dir"
            code_project_name="${cloud_name}-${code_dir}"
            cd "${current_dir}/code/${code_dir}/${code_project_name}-all"
            $GRADLE_HOME/bin/gradle --no-daemon buildAndDeployToLocalLib1 -x test
            cd ..
        fi
    # fi
done
echo "编译子工程结束"
fi


