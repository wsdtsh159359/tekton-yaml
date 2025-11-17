#!/bin/bash
set -e

# 清理workspace
rm -rf  /var/crp/bos/*

# 下载安装包
# 补丁版本号
setup_version=$1

/opt/tools/jfrog rt dl "constallation-patch/${setup_version}/setup/*.zip" "/var/crp/bos/" --flat=true --explode=true --server-id="patch"



# 解压zip包，生成纯jar包目录
cd /var/crp/bos
mkdir -p zip/bos
mkdir -p lib/bos
rm -rf bos-setup/apppackage/trd/trd-legacy.zip||true
unzip bos-setup/apppackage/bos/\*.zip -d zip/bos/
find  -L zip/bos/ -name "*.jar" -exec mv {} lib/bos \;

# 删除SNAPSHOT的jar包
rm -rf /var/crp/bos/lib/bos/*SNAPSHOT*.jar
# groupId
groupId=com.kingdee
folder="/var/crp/bos/lib/bos/"
files=`ls $folder`
for file in $files
do
    filename=`basename $file`
    filepath=$folder$filename
    jar_name=$(echo ${filename%\.*})
    jar_version=$(echo ${jar_name##*-})
    artifactId=$(echo ${jar_name%-*})
    mvn deploy:deploy-file -DgroupId=$groupId  -DartifactId=$artifactId -Dversion=$jar_version  -Dfile=$filepath   -DrepositoryId=maven-bos$setup_version-releases  -Durl=http://172.17.201.20:30081/repository/maven-bos$setup_version-releases/
done