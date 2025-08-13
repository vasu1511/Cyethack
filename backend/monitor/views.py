from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.conf import settings
from django.utils.dateparse import parse_datetime
from .models import Host, Process
from .serializers import HostDataSerializer
from django.db import transaction
# from dateutil import parser

def check_api_key(request):
    return request.headers.get("X-API-Key") == settings.API_KEY

def bytes_to_gb(bytes_val):
    return round(bytes_val / (1024**3), 2)

@api_view(["POST"])
def receive_process_data(request):
    if not check_api_key(request):
        return Response({"error": "Unauthorized"}, status=401)

    serializer = HostDataSerializer(data=request.data)
    if serializer.is_valid():
        data = serializer.validated_data
        system_info = data["system_info"]
        total_ram_gb = (system_info["total_ram"])
        used_ram_gb = (system_info["used_ram"])
        available_ram_gb = (system_info["available_ram"])
        storage_total_gb = (system_info["storage_total"])
        storage_used_gb = (system_info["storage_used"])
        storage_free_gb = (system_info["storage_free"])
        with transaction.atomic():
            host, _ = Host.objects.update_or_create(
                hostname=data["hostname"],
                defaults={
                    # "system_name": system_info["system_name"],
                    "operating_system": system_info["operating_system"],
                    "processor": system_info["processor"],
                    "num_cores": system_info["num_cores"],
                    "num_threads": system_info["num_threads"],
                    "total_ram": total_ram_gb,
                    "used_ram": used_ram_gb,
                    "available_ram": available_ram_gb,
                    "storage_total": storage_total_gb,
                    "storage_used": storage_used_gb,
                    "storage_free": storage_free_gb,
                }
            )
            Process.objects.filter(host=host).delete()
            for proc in data["processes"]:
                Process.objects.create(
                    host=host,
                    pid=proc["pid"],
                    name=proc["name"],
                    cpu_usage=proc["cpu_usage"],
                    memory_usage=proc["memory_usage"],
                    parent_pid=proc["parent_pid"],
                    timestamp=data["timestamp"]
                )
        # with transaction.atomic():
        #     host, _ = Host.objects.get_or_create(hostname=data["hostname"])
        #     Process.objects.filter(host=host).delete()
        #     for proc in data["processes"]:
        #         Process.objects.create(
        #             host=host,
        #             pid=proc["pid"],
        #             name=proc["name"],
        #             cpu_usage=proc["cpu_usage"],
        #             memory_usage=proc["memory_usage"],
        #             parent_pid=proc["parent_pid"],
        #             timestamp=(data["timestamp"])
        #         )
        return Response({"status": "success"})
    return Response(serializer.errors, status=400)

@api_view(["GET"])
def get_latest_processes(request):
    hostname = request.GET.get("hostname")
    if not hostname:
        return Response({"error": "hostname required"}, status=400)

    try:
        host = Host.objects.get(hostname=hostname)
    except Host.DoesNotExist:
        return Response({"error": "host not found"}, status=404)

    processes = Process.objects.filter(host=host)
    process_data = [
        {
            "pid": p.pid,
            "name": p.name,
            "cpu_usage": p.cpu_usage,
            "memory_usage": p.memory_usage,
            "parent_pid": p.parent_pid
        }
        for p in processes
    ]

    system_info = {
        # "system_name": host.system_name,
        "operating_system": host.operating_system,
        "processor": host.processor,
        "num_cores": host.num_cores,
        "num_threads": host.num_threads,
        "total_ram": host.total_ram,
        "used_ram": host.used_ram,
        "available_ram": host.available_ram,
        "storage_total": host.storage_total,
        "storage_used": host.storage_used,
        "storage_free": host.storage_free,
    }

    return Response({
        "hostname": host.hostname,
        "last_updated": host.last_updated,
        "system_info": system_info,
        "processes": process_data
    })