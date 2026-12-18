FROM jenkins/jenkins:lts-jdk17

# 强制 IPv4：容器内 IPv6 路由不可达时会导致插件管理器卡在连接阶段
ENV JAVA_TOOL_OPTIONS="-Djava.net.preferIPv4Stack=true"
# 插件制品走清华镜像；更新中心元数据仍由插件管理器按默认链路解析
ENV JENKINS_UC_DOWNLOAD="https://mirrors.tuna.tsinghua.edu.cn/jenkins/"

# 预置常用插件；传递依赖由镜像内插件管理器解析
RUN jenkins-plugin-cli --plugins \
    git \
    workflow-aggregator \
    blueocean \
    timestamper \
    ansicolor \
    ssh-agent \
    matrix-auth
