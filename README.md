# 校园周边美食推荐系统前端

基于 Flask 后端和 Vue3、Vite、Vue Router、Pinia、Axios、Element Plus、SCSS 构建的校园周边美食推荐系统。

## 功能

- 首页导航、轮播式首屏、搜索、美食推荐、分类导航
- 美食列表筛选、排序、分页
- 美食详情、评分评论、收藏点赞
- 登录注册、个人中心、收藏管理
- 排行榜 Top10
- 管理员后台：美食、分类、用户、评论管理
- 路由守卫、登录拦截、管理员权限控制
- Axios 统一封装、Flask Session 登录态、统一异常处理
- SQLite 演示数据：32 条以上美食数据，支持后台新增、编辑、删除

## 目录结构

```text
src
├─ api
├─ assets
│  └─ styles
├─ components
├─ layouts
├─ mock
├─ router
├─ stores
├─ utils
├─ views
│  └─ admin
├─ App.vue
└─ main.js
```

## 启动后端

```bash
pip install -r requirements.txt
python app.py
```

后端默认地址：

```text
http://localhost:5000
```

## 启动前端

另开一个终端：

```bash
npm install
npm run dev
```

默认访问地址：

```text
http://localhost:5173
```

示例账号：

```text
管理员：admin / 123456
普通用户：student1 / 123456
```

## 构建

```bash
npm run build
npm run preview
```
