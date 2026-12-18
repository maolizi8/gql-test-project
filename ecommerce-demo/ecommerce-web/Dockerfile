# ---- 构建阶段：打包静态资源 ----
FROM node:22-slim AS build

WORKDIR /app

COPY package.json package-lock.json ./
# 国内构建走 npmmirror；团队内网可换成内部源
RUN npm ci --registry=https://registry.npmmirror.com

COPY . .
RUN npm run build

# ---- 托管阶段：nginx 托管静态文件并反代接口 ----
FROM nginx:1.27-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
