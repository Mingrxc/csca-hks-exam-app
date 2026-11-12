# 小程序前端

微信小程序的 uni-app 工程。页面、请求封装、资源和应用配置都在 `src/`，测试通过 Node.js 运行。

## 文件树

```text
client/
├── src/               # 页面、组件、业务状态与运行资源
├── tests/             # 页面交互与接口适配的回归用例
├── package.json       # 依赖声明及开发、构建、测试命令
├── package-lock.json  # 锁定前端依赖及版本
├── vite.config.js     # uni-app 插件、源码别名与静态资源构建处理
├── uni.scss           # 原生控件使用的 Sass 样式变量
├── .env.example       # 开发和生产模式共用的 API 配置模板
└── README.md          # 本层目录说明
```

## 维护入口

- 改功能先到[前端源码](src/README.md)找入口，改 AppID、版本号或页面注册时从 `src/` 下的对应配置入手。
- 在 `client/` 运行 `npm ci` 安装依赖，`npm run dev:mp-weixin` 启动微信开发构建。开发者工具导入 `dist/dev/mp-weixin`。
- 生产构建使用 `npm run build:mp-weixin`，产物在 `dist/build/mp-weixin`。API 地址与模式配置见[根目录说明](../README.md#前端)，回归命令见[前端测试](tests/README.md)。
