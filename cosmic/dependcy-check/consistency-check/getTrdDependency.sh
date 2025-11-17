#!/bin/bash
set -e
# 代码模块名称
module_name=$1
# 当前文件路径
current_dir=$2
json_path=$3

# 第三方包路径
trdlib=/home/jenkins/trd
# boslib
boslib=/home/jenkins/bos
# 业务构建包
bizlib=/home/jenkins/biz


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
echo ${current_dir}
if [ -d "${current_dir}/code" ]; then
set -e
echo "code编译"
build="${current_dir}/code/build"

jar_path="${build}/${module_name}/jar"
chmod a+x /usr/local/bin/gradle
# 修改工程父级config.gadle文件及子模块build.gradle，将引包地址 改为当前机器的jar包仓库地址
update_parrent_gradle_config "${current_dir}"
update_child_gradle_config "${current_dir}"

cd dependency-check
# 需要执行的所有gadle文件
gradle_files=($(find ${current_dir}/code -type f -name "build.gradle" | awk BEGIN{RS=EOF}'{gsub(/\n/," ");print}'))


for gradlefile in ${gradle_files[*]};
do
# 追加空字符串到gadle编译文件末尾
echo "  " >> ${gradlefile}
jar_name=$(basename $(dirname ${gradlefile}))
if  [[ ${jar_name} != *all ]];then
echo ${jar_name}
cat << EOF >> ${gradlefile}
import java.security.MessageDigest
static def generateMD5(final file) {
    MessageDigest digest = MessageDigest.getInstance("MD5")
    file.withInputStream(){is->
        byte[] buffer = new byte[8192]
        int read = 0
        while( (read = is.read(buffer)) > 0) {digest.update(buffer, 0, read);}
    }
    byte[] md5sum = digest.digest()
    BigInteger bigInt = new BigInteger(1, md5sum)
    return bigInt.toString(16)
}
task getTrdDependency() {
    def file = new File(String.format("./%s.json",project.name))
    file.write("")
    def jsonFile = String.format("{\"projectName\":\"%s\",\"trdLibs\":[",project.name)
    configurations.compile.files.each {
        if(it.getParent().contains("trd")){jsonFile = jsonFile.concat(String.format("{\"jar\":\"%s\",\"md5\":\"%s\"},",it.getName(),generateMD5(it)))}
    }
    if (jsonFile.endsWith(",")){jsonFile=jsonFile[0..-2]}
    jsonFile = jsonFile.concat("]}")
    file.append(jsonFile)
}
EOF
#whoami
#/usr/local/bin/gradle -b ${gradlefile} --no-daemon getTrdDependency
fi
done

for gradlefile in ${gradle_files[*]};
do
# 追加空字符串到gadle编译文件末尾
echo "  " >> ${gradlefile}
projectfiles=${gradlefile}
echo ${projetfiles}
jar_name=$(basename $(dirname ${gradlefile}))
if  [[ ${jar_name} == *all ]];then
echo ${jar_name}
cat << EOF >> ${gradlefile}
task getBuildProject()<<{
    projectname.eachWithIndex {  pname ,index  ->
        def tempFile = new File( projectDir.getAbsolutePath() + '/../' + pname +'/build.gradle' )
        println tempFile.getAbsolutePath();
        if(tempFile.isFile()){
            task "buildprojects1_\${pname}_build"(type: GradleBuild){
                buildFile = projectDir.getAbsolutePath() + '/../' + pname +'/build.gradle'
                def  tempList  = new ArrayList<String>();
                tempList.add('getTrdDependency');

                tasks = tempList;
            }
            buildtasknames.add("buildprojects1_\${pname}_build");
            tasks."buildprojects1_\${pname}_build".execute();
        }
    }
}
EOF
/usr/local/bin/gradle -b ${gradlefile} --no-daemon getBuildProject
fi
done
fi