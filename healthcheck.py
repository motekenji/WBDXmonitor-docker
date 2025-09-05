#!/usr/bin/env python3
import urllib.request
import sys

try:
    # 尝试访问本地HTTP服务
    response = urllib.request.urlopen('http://localhost:80', timeout=5)
    if response.getcode() == 200:
        sys.exit(0)  # 健康
    else:
        sys.exit(1)  # 不健康
except Exception as e:
    print(f"Health check failed: {e}")
    sys.exit(1)  # 不健康
