#!/bin/bash
set -e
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
    find ${local_code_path} -name "config.gradle" -type f |xargs sed -i 's#^[ \t]*unittest[ \t]*:.*[ \t]*$#    unittest:'\'$unittestlib\'',#g'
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
    find ${local_code_path} -name "build.gradle"  -type f |xargs sed -i 's#^[ \t]*def[ \t]*unittest[ \t]*=.*[ \t]*$#    def unittest='\'$unittestlib\''#g'
}

# 循环创建不存在的文件目录
function do_loop_mkdir(){
    for i in $* ;
    do
    if [[ ! -d $i ]]; then
        mkdir -p $i
    fi
    done
}

##逻辑开始的地方

# 代码模块名称
module_name=$1
# 测试用例构建的modulename
test_module_name=$2
# 当前文件路径
current_dir=$3
# 是否需要打包
need_package=$4

# 第三方包路径
trdlib=/home/jenkins/trd
# boslib
boslib=/home/jenkins/bos
# 业务构建包
bizlib=/home/jenkins/biz
# 业务构建包
unittestlib=/home/jenkins/build-unittest/biz
mkdir -p $unittestlib

build="${current_dir}/unittest/code/build"

jar_path="${build}/${test_module_name}/jar"

do_loop_mkdir "${jar_path}"


# 修改工程父级config.gadle文件及子模块build.gradle，将引包地址 改为当前机器的jar包仓库地址
update_parrent_gradle_config "${current_dir}"
update_child_gradle_config "${current_dir}"


# build时间戳
build_date_stamp=$(date "+%Y%m%d%H%M%S")
# 需要执行的所有gadle文件
gradle_files=($(find ${current_dir} -type f -name "build.gradle" | awk BEGIN{RS=EOF}'{gsub(/\n/," ");print}'))
for gradlefile in ${gradle_files[*]};
do
# 追加空字符串到gadle编译文件末尾
echo "  " >> ${gradlefile}
# 给工程文件添加编译时间和版本编号
cat << EOF >> ${gradlefile}

    jar {
        manifest {
            attributes 'Builddate':'${build_date_stamp}'
            attributes 'Release':'dev'
        }
    }
EOF
done

export JAVA_HOME=/usr/local/jdk17
export PATH=$JAVA_HOME/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:$GRADLE_HOME/bin
echo "当前java版本"
java -version
echo "当前gradle版本"
$GRADLE_HOME/bin/gradle -v

# 开始执行编译
cd "${current_dir}/unittest/code/${module_name}-business-unittest-all"
$GRADLE_HOME/bin/gradle --no-daemon buildAndDeployToLocalLib1 -x test


