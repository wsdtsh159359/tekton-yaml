#!/bin/bash
set -e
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




# 镜像版本
build_image=$8
# 构建号
build_num=$9
echo "当前编译脚本接收到的构建编号:${build_num}"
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

function create_config_gradle() {
echo "开始配置conifg.gradle"
rm -f $current_dir/code/config.gradle
cat>$current_dir/code/config.gradle<<EOF
ext
{
  path=[
      trd:"${trdlib}",
      boscorelib:"${boslib}",
      bos:"${boslib}",
      currentapp:"${jar_path}",
      biz:"${bizlib}",
      outputdir:"${jar_path}"
  ]
}
EOF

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


## 创建应用包
function create_apppackage()
{
    apppkg_tool=$1
    jar_path=$2
    datamodel_path=$3
    outputdir=$4
    modulename=$5
    trdlib=$6
    apptype=$7
    cloud_name=$8
    app_name=$9
    build_num=${10}
    branch=${11}
    commitid=${12}
    app_buildnumber=${13}

    lib_path=".:${apppkg_tool}:${trdlib}/*"
    echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### start archive [(${lib_path}) (${jar_path}) (${datamodel_path}) (${outputdir})] ###"
    if [ ! -f ${apppkg_tool} ]; then
        echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### [(${apppkg_tool})] not exist ###"
        exit 1
    fi

    RETURN=0
    case "${apptype}" in
        all)
            if [ ! -d ${jar_path} ]; then
                echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### [(${jar_path})] not exist ###"
            fi
            if [ ! -d ${datamodel_path} ]; then
                echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### [(${datamodel_path})] not exist ###"
                exit 1
            fi
            ;;
        app)
            if [ ! -d ${jar_path} ]; then
                echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### [(${jar_path})] not exist ###"
                exit 1
            fi
            ;;
        datamodel)
            if [ ! -d ${datamodel_path} ]; then
                echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### [(${datamodel_path})] not exist ###"
                exit 1
            fi
            ;;
        *)
            if [ "x${apptype}" != "x" ]; then
                echo "Usage: checktype {all|app|datamodel}"
                exit 1
            else
                if [ ! -d ${jar_path} ]; then
                    echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### [(${jar_path})] not exist ###"
                    exit 1
                fi
                if [ ! -d ${datamodel_path} ]; then
                    echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### [(${datamodel_path})] not exist ###"
                    exit 1
                fi
            fi
    esac

    if [ ! -d ${outputdir} ]; then
        echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### [(${outputdir})] not exist ###"
        exit 1
    fi
    if [ ! -d ${trdlib} ]; then
        echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### [(${trdlib})] not exist ###"
        exit 1
    fi

    apppkg_name="${modulename}.zip"
    datamodelpkg_name="${modulename}-dm.zip"
    echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### [java -cp ${lib_path} kd.bos.upgrade.AppPackage \"${jar_path}\" \"${datamodel_path}\" \"${outputdir}\" \"${modulename}\" ${app_buildnumber}] ###"
    if [ ! -z ${app_buildnumber} ]; then

        datamodelpkg_name="${modulename}-dm-${app_buildnumber}.zip"
        java -cp ${lib_path} kd.bos.upgrade.AppPackage "${jar_path}" "${datamodel_path}" "${outputdir}" "${modulename}" "${cloud_name}" "${app_name}" "${build_num}" "${branch}" "${commitId}" "${app_buildnumber}"

    else
        java -cp ${lib_path} kd.bos.upgrade.AppPackage "${jar_path}" "${datamodel_path}" "${outputdir}" "${modulename}" "${cloud_name}" "${app_name}" "${build_num}" "${branch}" "${commitId}"
    fi
    RETURN=0
    case "${apptype}" in
        all)
            if [ ! -f "${outputdir}/${modulename}.zip" ]; then
                echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### Failed to compress file. [${outputdir}/${apppkg_name}] not exist###"
                RETURN=1
            fi
            if [ ! -f "${outputdir}/${datamodelpkg_name}" ]; then
                echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### Failed to compress file. [${outputdir}/${datamodelpkg_name}] not exist###"
                RETURN=1
            fi
            ;;
        app)
            if [ ! -f "${outputdir}/${apppkg_name}" ]; then
                echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### Failed to compress file. [${outputdir}/${apppkg_name}] not exist###"
                RETURN=1
            fi
            ;;
        datamodel)
            if [ ! -f "${outputdir}/${datamodelpkg_name}" ]; then
                echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### Failed to compress file. [${outputdir}/${datamodelpkg_name}] not exist###"
                RETURN=1
            fi
            ;;
        *)
            if [ "x${apptype}" != "x" ]; then
                echo "Usage: checktype {all|app|datamodel}"
                RETURN=1
            else
                if [ ! -f "${outputdir}/${apppkg_name}" ]; then
                    echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### Failed to compress file. [${outputdir}/${apppkg_name}] not exist###"
                    RETURN=1
                fi
                if [ ! -f "${outputdir}/${datamodelpkg_name}" ]; then
                    echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### Failed to compress file. [${outputdir}/${datamodelpkg_name}] not exist###"
                    RETURN=1
                fi
            fi
    esac

    # if [ ! -f "${outputdir}/${apppkg_name}" ]; then
        # echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### Failed to compress file. [${outputdir}/${apppkg_name}] not exist###" | tee -a ${logfile}
        # exit 1
    # fi
    # if [ ! -f "${outputdir}/${datamodelpkg_name}" ]; then
        # echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### Failed to compress file. [${outputdir}/${datamodelpkg_name}] not exist###" | tee -a ${logfile}
        # exit 1
    # fi
    if [ "${RETURN}" -ne 0 ]; then
        echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### archive error, ${RETURN} ###"
        exit ${RETURN}
    fi

    echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### archive completed [${lib_path}) (${jar_path}) (${datamodel_path}) (${outputdir})] ###"
}






# 开始执行编译
if [ -d "${current_dir}/code" ]; then
set -e
echo "【java代码编译进行中】"
build="${current_dir}/code/build"

jar_path="${build}/${module_name}/jar"
mkdir -p $jar_path
mkdir -p jar_path
unittest_report_path="${build}/${module_name}/unittest-report"
mkdir -p $unittest_report_path

appType="app"
# 修改工程父级config.gadle文件及子模块build.gradle，将引包地址 改为当前机器的jar包仓库地址
update_parrent_gradle_config "${current_dir}"
# create_config_gradle
update_child_gradle_config "${current_dir}"

# build时间戳
build_date_stamp=$(date '+%Y-%m-%d %H:%M:%S')
# 获取gradle版本信息
if [ -z "$GRADLE_HOME" ]; then
   chmod a+x /usr/local/bin/gradle
fi
gradle_version=$(gradle -v |sed -n '3p')
#java_version=$(java -version 2>&1 | sed '1!d' | sed -e 's/"//g' -e 's/version//' | awk '{print $2}')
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
#/usr/local/bin/gradle  --no-daemon buildAndDeployToLocalLib1
if [ -z "$GRADLE_HOME" ]; then
   chmod +x /usr/local/bin/gradle
   /usr/local/bin/gradle  --no-daemon buildAndDeployToLocalLib1
else
   echo "当前java版本"
   java -version
   echo "当前gradle版本"
   $GRADLE_HOME/bin/gradle -v
   $GRADLE_HOME/bin/gradle --no-daemon --no-build-cache buildAndDeployToLocalLib1
fi

# 删除带resource的jar包
cd "${jar_path}"
rm -rf *sources.jar
# 再次遍历上传有单元测试报告的jar工程
#for gradlefile in ${gradle_files[*]};
#do
#  jar_name=$(basename $(dirname ${gradlefile}))
#  if [ -f "${current_dir}/code/${jar_name}/build/reports/tests/test/index.html" ]; then
#      echo "请注意：有单元测试用例错误，构建中止，请先修正用例.................."
#      exit 1
#  fi
#done

echo "开始拷贝编译包:"
cp -f *.jar $bizlib
echo "查看下载的提示语包目录:"
ls /workspace/$module_name/
echo "开始移动提示语包:"
mv  /workspace/$module_name/*.jar $jar_path||true
echo $?
set +e
fi

apppkg_tool=$4
buildappnumber=$7
outputdir="${current_dir}/zip"
do_loop_mkdir "${outputdir}"
# 判断是否需要打包
if [[ "${need_package}" == "true" ]]; then
   # datamodel_path="${current_dir}/datamodel/devops/1.5/devops_demo"
   # 工具包路径
   # 元数据路径
   datamodel_path=$5
   if [ -d "${datamodel_path}" ]; then

        datamodel_version="$datamodel_path/1.5/main"
        for file in `ls $datamodel_version`
            do
                do_loop_mkdir "$datamodel_version/$file/metadata"
                do_loop_mkdir "$datamodel_version/$file/dbschema"
                do_loop_mkdir "$datamodel_version/$file/preinsdata/xml"
            done
        if [ "${appType}" == "app" ];then
            appType="all"
        else
            appType="datamodel"
        fi
   fi
else
   appType="app"
fi
create_apppackage "${apppkg_tool}" "${build}" "${datamodel_path}" "${outputdir}" "${module_name}" "${trdlib}"  "${appType}" "${cloud_name}" "${app_name}" "${build_num}" "${branch}" "${commitid}" "${buildappnumber}"
