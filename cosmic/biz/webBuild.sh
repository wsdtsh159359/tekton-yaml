#!/bin/bash
set -e
# 方法区
# 循环创建不存在的文件目录
function do_loop_mkdir(){
    for i in $* ;
    do
    if [[ ! -d $i ]]; then
        mkdir -p $i
    fi
    done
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
    echo "[$(date "+%Y-%m-%d %H:%M:%S")] ### [java -cp ${lib_path} kd.bos.upgrade.AppPackage \"${jar_path}\" \"${datamodel_path}\" \"${outputdir}\" \"${modulename}\" ${app_buildnumber}] ###"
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

# 第三方包路径
trdlib=/home/jenkins/trd
# boslib
boslib=/home/jenkins/bos
# 业务构建包
bizlib=/home/jenkins/biz
# 应用的module_name
module_name=$1
# 打web的module_name
web_module_name=$2
# 当前的目录路径
current_dir=$3
# datamodule目录路径
datamodel_path=$4
# 要转移的jar
web_app_scopes=$5
# sql.version
buildappnumber=$6

# 拼接出之前构建出来的jar的地址
build="${current_dir}/code/build"
source_dir="${build}/${module_name}/jar"
# 创建放web包的目录,循环创建并复制过去
destdir="${build}/${web_module_name}"
web_datamodel_path=${destdir}/datamodel
do_loop_mkdir "${web_datamodel_path}"
cp -pf ${datamodel_path}/datamodel.xml ${web_datamodel_path}

web_app_scopes_arr=$(echo $web_app_scopes|tr "," "\n")
     for web_app_scope in ${web_app_scopes_arr[*]}
      do
       jarpath="${source_dir}/${web_app_scope}"
       echo “查看生成的jar包：”
       ls ${jarpath}
       mkdir -p ${destdir}/jar && mkdir -p ${destdir}/datamodel && cp -pf  ${jarpath} ${destdir}/jar
     done
ls "${destdir}"
# 打包
apppkg_tool="/workspace/script/tekton/cosmic/bos-upgrade-1.0.jar"
outputdir="${current_dir}/zip"
create_apppackage "${apppkg_tool}" "${build}" "${web_datamodel_path}" "${outputdir}" "${web_module_name}" "${trdlib}"  "all" "${buildappnumber}"
