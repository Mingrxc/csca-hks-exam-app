# 小程序源码

前端的应用入口、路由、页面和运行资源都在这里。页面经领域模块发起请求，跨页数据交给 Store。

## 文件树

```text
src/
├── main.js        # 创建 Vue 应用并安装 Pinia
├── App.vue        # 初始化语言和会话，退到后台时保存练习
├── manifest.json  # 微信 AppID、版本和构建设置
├── pages.json     # 注册页面、标签栏与 easycom 组件
├── pages/         # 路由对应的页面与用户交互
├── features/      # 领域接口和页面级状态
├── api/           # 请求传输和接口字段转换
├── stores/        # 用户和考试的跨页状态
├── shared/        # 会话、导航、请求状态及确认弹窗
├── components/    # 多个页面共用的视图组件
├── i18n/          # 中英文文案与原生导航语言
├── constants/     # 品牌、分享和考试配置
├── types/         # 页面与领域模块共用的类型
├── styles/        # 全局样式和设计变量
├── static/        # 随小程序构建发布的图片资源
├── utils/         # 不依赖具体业务流程的辅助函数
└── README.md      # 本层目录说明
```

## 维护入口

- 找页面从 [pages](pages/README.md) 开始，查看请求和数据映射用 [features](features/README.md) 与 [api](api/README.md)。跨页进度看 [stores](stores/README.md)，会话和通用交互看 [shared](shared/README.md)。
- 找视觉和文案看 [components](components/README.md)、[styles](styles/README.md)、[i18n](i18n/README.md) 和 [static](static/README.md)。
- 改公共定义看 [constants](constants/README.md)、[types](types/README.md) 与 [utils](utils/README.md)。新增可访问页面时同步核对 `pages.json`。

`main.js` 注册页面显示与隐藏钩子，配合 [SessionPrompts](components/SessionPrompts/README.md) 只在当前可见页展示登录后的提示。题目中英文选择由[练习领域](features/exam/README.md)管理，与 `i18n` 的界面语言独立。
