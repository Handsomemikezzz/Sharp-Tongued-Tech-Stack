# Vercel 部署问题排查指南

## 当前配置状态

### 已修复的问题
1. ✅ FastAPI 路由从 `/api/roast` 改为 `/roast`（避免路径重复）
2. ✅ 添加 mangum 适配器
3. ✅ 前端 API 地址根据环境自动选择
4. ✅ 配置静态文件路由

### 可能的问题和解决方案

## 问题 1: 404 错误

### 检查清单
- [ ] 确认访问路径是 `/api/roast`（不是 `/api/api/roast`）
- [ ] 检查 Vercel 函数日志，查看是否有运行时错误
- [ ] 确认 `api/index.py` 正确导出 `handler`

### 测试方法
1. 访问 `https://your-domain.vercel.app/api/roast`（应该返回 405 Method Not Allowed，因为需要 POST）
2. 使用 curl 测试：
   ```bash
   curl -X POST https://your-domain.vercel.app/api/roast \
     -H "Content-Type: application/json" \
     -d '{"target": "Python", "speak": false}'
   ```

## 问题 2: 模块导入错误

如果出现 `ModuleNotFoundError`，可能是路径问题。

### 解决方案
确保 `api/index.py` 中的路径配置正确（已添加）。

## 问题 3: 依赖安装失败

### 检查
- [ ] 确认 `requirements.txt` 在项目根目录
- [ ] 检查 Vercel 构建日志中的依赖安装部分
- [ ] 确认所有依赖版本兼容

## 问题 4: 环境变量未配置

### 必需的环境变量
- `HF_TOKEN`: HuggingFace API Token

### 配置方法
在 Vercel 项目设置 → Environment Variables 中添加

## 调试步骤

1. **查看 Vercel 函数日志**
   - 进入 Vercel Dashboard
   - 选择项目 → Functions → 查看日志

2. **测试 API 端点**
   ```bash
   # 测试根路径
   curl https://your-domain.vercel.app/
   
   # 测试 API（应该返回 405）
   curl https://your-domain.vercel.app/api/roast
   
   # 测试 POST 请求
   curl -X POST https://your-domain.vercel.app/api/roast \
     -H "Content-Type: application/json" \
     -d '{"target": "Python"}'
   ```

3. **检查前端控制台**
   - 打开浏览器开发者工具
   - 查看 Network 标签页
   - 检查 API 请求的响应

## 常见错误和解决方案

### 错误: "Cannot find module 'backend'"
**解决**: 已添加路径处理，如果仍有问题，检查项目结构

### 错误: "Handler not found"
**解决**: 确认 `api/index.py` 导出 `handler` 变量

### 错误: 405 Method Not Allowed
**解决**: 这是正常的，说明路由工作，但需要使用 POST 方法

### 错误: 500 Internal Server Error
**解决**: 查看 Vercel 函数日志，检查运行时错误

## 验证部署

部署成功后，应该能够：
1. ✅ 访问根路径显示前端页面
2. ✅ POST `/api/roast` 返回流式数据
3. ✅ 前端可以正常调用 API

## 如果问题依然存在

请提供以下信息：
1. Vercel 函数日志的完整错误信息
2. 浏览器控制台的错误信息
3. Network 标签页中的请求和响应详情
4. 具体的错误 URL 和状态码


