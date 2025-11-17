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
    app_buildnumber=$8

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
    echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### [java -cp ${lib_path} kd.bos.upgrade.UnittestAppPackage \"${jar_path}\" \"${datamodel_path}\" \"${outputdir}\" \"${modulename}\" ${app_buildnumber}] ###"
    if [ ! -z ${app_buildnumber} ]; then
        datamodelpkg_name="${modulename}-dm-${app_buildnumber}.zip"
        java -cp ${lib_path} kd.bos.upgrade.UnittestAppPackage "${jar_path}" "${datamodel_path}" "${outputdir}" "${modulename}" "${app_buildnumber}"
    else
        java -cp ${lib_path} kd.bos.upgrade.UnittestAppPackage "${jar_path}" "${datamodel_path}" "${outputdir}" "${modulename}"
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


# 开始执行编译
cd "${current_dir}/unittest/code/${module_name}-business-unittest-all"
if [ -z "$GRADLE_HOME" ]; then
   chmod +x /usr/local/bin/gradle
   /usr/local/bin/gradle  --no-daemon buildAndDeployToLocalLib1
else
   $GRADLE_HOME/bin/gradle -v
   $GRADLE_HOME/bin/gradle --no-daemon buildAndDeployToLocalLib1
fi



cd $current_dir
echo "查看工作空间"
# 删除带resource的jar包
cd "${jar_path}"
echo "当前jar路径"
echo "${jar_path}"
rm -rf *sources.jar
ls -a
echo "复制jar到目录"
cp -f * "${unittestlib}"
echo $?
set +e




# 判断是否需要打包
if [[ "${need_package}" == "true" ]]; then
   # datamodel_path="${current_dir}/datamodel/devops/1.5/devops_demo"
   # 工具包路径
   apppkg_tool=$5
   # 元数据路径
   datamodel_path=$6
   # sql.version
   buildappnumber=$7
   #cloudname
   cloudname=$8


   outputdir="${current_dir}/zip"
   do_loop_mkdir "${outputdir}"
#    用来找是不是有这个路径，以防gitlab没有,报错
   clould_unit_path="${datamodel_path}/1.5/${cloudname}"


   if [[ ! -d ${clould_unit_path} ]]; then
        clould_unit_path="${datamodel_path}/1.5/main/${cloudname}"
    fi

   for file in `ls $clould_unit_path`
    do
        do_loop_mkdir "$clould_unit_path/$file/metadata"
        do_loop_mkdir "$clould_unit_path/$file/dbschema"
        do_loop_mkdir "$clould_unit_path/$file/preinsdata/xml"
        ls "$clould_unit_path/$file"
    done
   create_apppackage "${apppkg_tool}" "${build}" "${datamodel_path}" "${outputdir}" "${test_module_name}" "${trdlib}"  "all" "${buildappnumber}"
fi


