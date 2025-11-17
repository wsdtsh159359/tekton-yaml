#!/usr/bin/env bash
        set -e
        needDiff="true"
        # 如果源码仓库本身没有Java代码
        if [ "$(params.codeUrl)" !=  "noJava" ];then
           # 本地跟踪远程分支
           git clone  $(params.repoUrl)
           # 获取到目标分支和源分支的不同之处
           cd $(params.moduleName)
           # 查看差异文件
           git diff  remotes/origin/$(params.targetBranch) remotes/origin/$(params.branch) --name-only -- '*/*.java' > /workspace/scan/$(params.moduleName)/patch.diff
           # 判断是否存在有差异的java文件，如果没有则直接返回成功，如果有则进行下一步逻辑处理
           if [ -f "/workspace/scan/$(params.moduleName)/patch.diff" ];then
              # 判断patch.diff文件行数是否为0
              if [ $(wc -l < /workspace/scan/$(params.moduleName)/patch.diff) -eq 0 ];then
                 needDiff="false"
              else
                 echo "切换到当前要合并的源分支："
                 git checkout -b $(params.branch) remotes/origin/$(params.branch)
                 # TODO 判断是否存在源分支删除java代码，然后申请合并的场景(单纯删除/又增又删)
                 touch /workspace/scan/$(params.moduleName)/final.diff
                 for i in `cat /workspace/scan/$(params.moduleName)/patch.diff`
                 do
                     file_path=/workspace/scan/$(params.moduleName)/$i
                     echo $file_path
                     if [ -f $file_path ];then
                        echo "为新增或修改的java文件"
                        echo $i >> /workspace/scan/$(params.moduleName)/final.diff
                     else
                        echo "当前文件在源分支中不存在,已删除"
                     fi
                 done
                 echo "查看最终要执行增量扫描的文件:"
                 cat /workspace/scan/$(params.moduleName)/final.diff
                 # 判断最终是否有新增或修改的java文件需要扫描，如果没有，则任务结束，退出容器
                 if [ $(wc -l < /workspace/scan/$(params.moduleName)/final.diff) -eq 0 ];then
                    needDiff="false"
                 else
                    #TODO
                    echo "开始执行聚合java和class文件逻辑"
                    sourceUrl=/workspace/scan/sonar/code
                    mkdir -p $sourceUrl
                    buildUrl=/workspace/scan/sonar/build/classes
                    mkdir -p $buildUrl
                    mkdir -p /sonar/classes
                    wget -qO build.zip $(params.classUrl)
                    mkdir -p /workspace/scan/$(params.moduleName)/sonar/classes
                    classesdir=/workspace/scan/$(params.moduleName)/sonar/classes
                    # 判断class文件是否成功下载，避免异常情况
                    if [ -f ./build.zip ];then
                        echo "开始解压class文件"
                        unzip -d  $classesdir ./build.zip > /dev/null
                        basedir="/workspace/scan/$(params.moduleName)/"
                        dir=$(ls $classesdir)
                        for line in `cat /workspace/scan/$(params.moduleName)/final.diff`
                        do
                            echo "当前差异文件:${line}"
                            cd $basedir && cp -rf --parents $line /workspace/scan/sonar/
                            for element in $dir
                            do
                                dir_or_file=$classesdir/$element
                                result=$(echo$/workspace/scan/$(params.moduleName)/$line | grep"${$element}")
                                if [[ "$result"!= "" ]]; then
                                   echo "匹配成功"
                                   if  [ -e "${dir_or_file}/build/classes" ]; then
                                       className=$(echo $line | sed 's/\\.java/\\.class/')
                                       echo "当前className:${className}"
                                   fi
                                else
                                   echo "匹配不成功"
                                fi
                            done
                        done
                    else
                        echo "无法获取到class文件，请仔细检查源码制品库情况！"
                    fi

                 fi
              fi
           else
              echo "如果分支间不存在有差异的java文件，不启动sonar扫描"
              needDiff="false"
           fi
        else
           echo "当前源码库没有java文件"
           needDiff="false"
        fi
        echo "${needDiff}">/workspace/scan/needDiff.txt