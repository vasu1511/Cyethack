from rest_framework import serializers
from .models import Host, Process

class ProcessSerializer(serializers.Serializer):
    pid = serializers.IntegerField()
    name = serializers.CharField()
    cpu_usage = serializers.FloatField()
    memory_usage = serializers.FloatField()
    parent_pid = serializers.IntegerField()

class SystemInfoSerializer(serializers.Serializer):
    # system_name = serializers.CharField()
    operating_system = serializers.CharField()
    processor = serializers.CharField()
    num_cores = serializers.IntegerField()
    num_threads = serializers.IntegerField()
    total_ram = serializers.FloatField()
    used_ram = serializers.FloatField()
    available_ram = serializers.FloatField()
    storage_total = serializers.FloatField()
    storage_used = serializers.FloatField()
    storage_free = serializers.FloatField()

class HostDataSerializer(serializers.Serializer):
    hostname = serializers.CharField()
    timestamp = serializers.DateTimeField()
    system_info = SystemInfoSerializer()
    processes = ProcessSerializer(many=True)
