import psutil
import socket
import json
import requests
from datetime import datetime
import os
import platform
import sys
import time

def resource_path(relative_path):
    """ PyInstaller compatible path finder """
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Config file ka correct path
config_path = resource_path("config.json")

with open(config_path, "r") as f:
    config = json.load(f)

API_URL = config["API_URL"]
API_KEY = config["API_KEY"]

def bytes_to_gb(bytes_val):
    return round(bytes_val / (1024**3), 2)

def get_disks_info():
    disks_info = []
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
            disks_info.append({
                "device": part.device,
                "mountpoint": part.mountpoint,
                "fstype": part.fstype,
                "total_gb": bytes_to_gb(usage.total),
                "used_gb": bytes_to_gb(usage.used),
                "free_gb": bytes_to_gb(usage.free),
                "percent_used": usage.percent
            })
        except PermissionError:
            continue
    return disks_info

def get_processes():
    process_list = []

    # Pehla pass: baseline
    for proc in psutil.process_iter(['pid','name','ppid']):
        try:
            proc.cpu_percent(interval=None)
        except:
            continue

    time.sleep(0.1)  # small delay for CPU measurement

    # Second pass: actual CPU & memory usage
    for proc in psutil.process_iter(['pid','name','memory_percent','ppid']):
        try:
            pid = proc.info['pid']
            name = proc.info['name']
            if not pid or not name:
                continue

            process_list.append({
                "pid": pid,
                "name": name,
                "cpu_usage": proc.cpu_percent(interval=0.1),
                "memory_usage": proc.info['memory_percent'],
                "parent_pid": proc.info['ppid']
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return process_list

def get_system_info():
    vm = psutil.virtual_memory()
    # primary disk (C:) for backward compatibility
    # try:
    # disk = psutil.disk_usage('/')
    #     storage_total = disk.total
    #     storage_used = disk.used
    #     storage_free = disk.free
    # except:
    #     storage_total = storage_used = storage_free = 0
    disks = get_disks_info()
    total_storage_gb = sum(d['total_gb'] for d in disks)
    used_storage_gb  = sum(d['used_gb'] for d in disks)
    free_storage_gb  = sum(d['free_gb'] for d in disks)

    system_info = {
    "system_name": socket.gethostname(),
    "operating_system": platform.system() + " " + platform.release(),
    "processor": platform.processor(),
    "num_cores": psutil.cpu_count(logical=False),
    "num_threads": psutil.cpu_count(logical=True),
    "total_ram": bytes_to_gb(vm.total),
    "used_ram": bytes_to_gb(vm.used),
    "available_ram": bytes_to_gb(vm.available),
    # total storage sum of all disks
    "storage_total": round(total_storage_gb,2),
    "storage_used": round(used_storage_gb,2),
    "storage_free": round(free_storage_gb,2),
    "disks": disks  # detailed info per partition
}
    return system_info

def main():
    hostname = socket.gethostname()
    system_info = get_system_info()
    data = {
        "hostname": hostname,
        "timestamp": datetime.now().isoformat(),
        "system_info": system_info,
        "processes": get_processes()
    }

    print(data, '><<><><><<')
    headers = {"X-API-Key": API_KEY, "Content-Type": "application/json"}

    try:
        response = requests.post(API_URL, json=data, headers=headers)
        print(f"Status: {response.status_code}, Response: {response.text}")
    except Exception as e:
        print(f"Error sending data: {e}")

if __name__ == "__main__":
    main()
