# 适配 Vercel 的入口文件
import os
import sys

# 确保可以导入 backend 模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mangum import Mangum
from backend.main import app

# Vercel 需要 ASGI 到 Lambda 的适配器
# 导出 handler 供 Vercel 调用
handler = Mangum(app, lifespan="off")