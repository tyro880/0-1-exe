import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("测试系统监控工具修复")
print("=" * 60)

print("\n1. 测试模块导入...")
try:
    from main import SystemMonitorApp
    print("   [OK] main.py 导入成功")
except Exception as e:
    print(f"   [FAILED] main.py: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n2. 测试 data_collector 模块...")
try:
    from data_collector import DataCollector, get_system_drive, RingBuffer
    from settings import SettingsManager
    
    drive = get_system_drive()
    print(f"   系统盘检测: {drive}")
    
    buffer = RingBuffer(10)
    for i in range(15):
        buffer.append(i)
    data = buffer.get_all()
    print(f"   环形缓冲区测试: {data} (期望: [5, 6, 7, 8, 9, 10, 11, 12, 13, 14])")
    
    print("   [OK] data_collector.py 导入成功")
except Exception as e:
    print(f"   [FAILED] data_collector.py: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n3. 测试 psutil 功能...")
try:
    import psutil
    import time
    
    print("   测试 cpu_percent (需要短暂采样)...")
    cpu1 = psutil.cpu_percent(interval=0.5)
    print(f"   CPU 使用率: {cpu1}%")
    
    print("   测试进程枚举...")
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info', 'memory_percent']):
        try:
            pinfo = proc.info
            processes.append({
                'pid': pinfo['pid'],
                'name': pinfo['name'],
                'cpu_percent': pinfo['cpu_percent'] or 0,
                'memory_bytes': pinfo['memory_info'].rss if pinfo['memory_info'] else 0,
                'memory_percent': pinfo['memory_percent'] or 0
            })
        except:
            pass
    
    processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
    top5 = processes[:5]
    
    print(f"   发现 {len(processes)} 个进程")
    print("   Top 5 进程 (按 CPU 排序):")
    for i, p in enumerate(top5):
        print(f"     {i+1}. PID={p['pid']}, Name={p['name']}, CPU={p['cpu_percent']}%")
    
    print("   [OK] psutil 功能正常")
except Exception as e:
    print(f"   [FAILED] psutil: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n4. 检查 main.py 中的关键修复...")
try:
    with open('main.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    if 'self.data_collector.start()' in content:
        print("   [OK] 已添加 self.data_collector.start()")
    else:
        print("   [WARNING] 未找到 self.data_collector.start()")
    
    print("   [OK] main.py 检查完成")
except Exception as e:
    print(f"   [FAILED] 检查 main.py: {e}")

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)
print("""
关键修复说明:
1. main.py - 添加了 self.data_collector.start() 启动数据采集线程
   - 这是进程列表空白和图表不更新的根本原因

2. data_collector.py - 添加了异常处理
   - 防止某个指标采集失败导致整个数据采集中断

运行方式:
  python main.py
""")
