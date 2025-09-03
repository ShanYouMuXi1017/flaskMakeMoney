import psutil
import time
from datetime import datetime
from flask import Blueprint
from app.utils import success_response, error_response, admin_required
from threading import Thread
import json
import os

monitor_bp = Blueprint('monitor', __name__, url_prefix='/monitor')

# 性能数据存储（生产环境应使用Redis或数据库）
performance_data = {
    'cpu_history': [],
    'memory_history': [],
    'disk_history': [],
    'network_history': [],
    'last_update': None
}


def collect_system_metrics():
    """收集系统指标"""
    try:
        # CPU使用率
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # 内存使用情况
        memory = psutil.virtual_memory()
        memory_info = {
            'total': memory.total,
            'available': memory.available,
            'percent': memory.percent,
            'used': memory.used,
            'free': memory.free
        }
        
        # 磁盘使用情况
        disk = psutil.disk_usage('/')
        disk_info = {
            'total': disk.total,
            'used': disk.used,
            'free': disk.free,
            'percent': (disk.used / disk.total) * 100
        }
        
        # 网络IO
        network = psutil.net_io_counters()
        network_info = {
            'bytes_sent': network.bytes_sent,
            'bytes_recv': network.bytes_recv,
            'packets_sent': network.packets_sent,
            'packets_recv': network.packets_recv
        }
        
        timestamp = datetime.now().isoformat()
        
        return {
            'timestamp': timestamp,
            'cpu': cpu_percent,
            'memory': memory_info,
            'disk': disk_info,
            'network': network_info
        }
    
    except Exception as e:
        print(f"收集系统指标失败: {e}")
        return None


def update_performance_data():
    """更新性能数据"""
    global performance_data
    
    metrics = collect_system_metrics()
    if metrics:
        # 保持最近100条记录
        max_records = 100
        
        performance_data['cpu_history'].append({
            'timestamp': metrics['timestamp'],
            'value': metrics['cpu']
        })
        performance_data['memory_history'].append({
            'timestamp': metrics['timestamp'],
            'value': metrics['memory']['percent']
        })
        performance_data['disk_history'].append({
            'timestamp': metrics['timestamp'],
            'value': metrics['disk']['percent']
        })
        performance_data['network_history'].append({
            'timestamp': metrics['timestamp'],
            'bytes_sent': metrics['network']['bytes_sent'],
            'bytes_recv': metrics['network']['bytes_recv']
        })
        
        # 限制历史记录数量
        for key in ['cpu_history', 'memory_history', 'disk_history', 'network_history']:
            if len(performance_data[key]) > max_records:
                performance_data[key] = performance_data[key][-max_records:]
        
        performance_data['last_update'] = metrics['timestamp']


@monitor_bp.route('/realtime', methods=['GET'])
@admin_required
def get_realtime_metrics(current_user):
    """获取实时系统指标"""
    metrics = collect_system_metrics()
    if metrics:
        return success_response(
            data=metrics,
            message="获取实时指标成功"
        )
    else:
        return error_response("获取实时指标失败", 500)


@monitor_bp.route('/history', methods=['GET'])
@admin_required
def get_performance_history(current_user):
    """获取性能历史数据"""
    return success_response(
        data=performance_data,
        message="获取历史数据成功"
    )


@monitor_bp.route('/processes', methods=['GET'])
@admin_required
def get_running_processes(current_user):
    """获取运行中的进程"""
    try:
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
            try:
                proc_info = proc.info
                proc_info['cpu_percent'] = proc.cpu_percent()
                processes.append(proc_info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        # 按CPU使用率排序
        processes.sort(key=lambda x: x.get('cpu_percent', 0), reverse=True)
        
        return success_response(
            data=processes[:20],  # 返回前20个进程
            message="获取进程列表成功"
        )
    
    except Exception as e:
        return error_response("获取进程列表失败", 500)


@monitor_bp.route('/system-info', methods=['GET'])
@admin_required
def get_system_info(current_user):
    """获取系统信息"""
    try:
        # 系统基本信息
        system_info = {
            'platform': psutil.os.name,
            'cpu_count': psutil.cpu_count(),
            'cpu_freq': psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None,
            'boot_time': datetime.fromtimestamp(psutil.boot_time()).isoformat(),
            'load_average': os.getloadavg() if hasattr(os, 'getloadavg') else None
        }
        
        # 内存信息
        memory = psutil.virtual_memory()
        swap = psutil.swap_memory()
        memory_info = {
            'virtual': memory._asdict(),
            'swap': swap._asdict()
        }
        
        # 磁盘信息
        disk_partitions = []
        for partition in psutil.disk_partitions():
            try:
                partition_usage = psutil.disk_usage(partition.mountpoint)
                disk_partitions.append({
                    'device': partition.device,
                    'mountpoint': partition.mountpoint,
                    'fstype': partition.fstype,
                    'usage': partition_usage._asdict()
                })
            except PermissionError:
                continue
        
        # 网络接口信息
        network_interfaces = {}
        for interface, addresses in psutil.net_if_addrs().items():
            network_interfaces[interface] = [addr._asdict() for addr in addresses]
        
        return success_response(
            data={
                'system': system_info,
                'memory': memory_info,
                'disk': disk_partitions,
                'network': network_interfaces
            },
            message="获取系统信息成功"
        )
    
    except Exception as e:
        return error_response("获取系统信息失败", 500)


@monitor_bp.route('/alerts', methods=['GET'])
@admin_required
def get_system_alerts(current_user):
    """获取系统告警信息"""
    try:
        alerts = []
        
        # CPU告警
        cpu_percent = psutil.cpu_percent(interval=1)
        if cpu_percent > 80:
            alerts.append({
                'type': 'cpu',
                'level': 'warning' if cpu_percent < 90 else 'critical',
                'message': f'CPU使用率过高: {cpu_percent:.1f}%',
                'timestamp': datetime.now().isoformat()
            })
        
        # 内存告警
        memory = psutil.virtual_memory()
        if memory.percent > 80:
            alerts.append({
                'type': 'memory',
                'level': 'warning' if memory.percent < 90 else 'critical',
                'message': f'内存使用率过高: {memory.percent:.1f}%',
                'timestamp': datetime.now().isoformat()
            })
        
        # 磁盘告警
        disk = psutil.disk_usage('/')
        disk_percent = (disk.used / disk.total) * 100
        if disk_percent > 80:
            alerts.append({
                'type': 'disk',
                'level': 'warning' if disk_percent < 90 else 'critical',
                'message': f'磁盘使用率过高: {disk_percent:.1f}%',
                'timestamp': datetime.now().isoformat()
            })
        
        return success_response(
            data=alerts,
            message="获取告警信息成功"
        )
    
    except Exception as e:
        return error_response("获取告警信息失败", 500)


# 后台任务：定期收集性能数据
def start_performance_monitoring():
    """启动性能监控后台任务"""
    def monitor_loop():
        while True:
            update_performance_data()
            time.sleep(30)  # 每30秒收集一次数据
    
    monitor_thread = Thread(target=monitor_loop, daemon=True)
    monitor_thread.start()
    print("性能监控已启动")
