from django.db import models



class Host(models.Model):
    hostname = models.CharField(max_length=255, unique=True)
    # system_name = models.CharField(max_length=255)
    operating_system = models.CharField(max_length=255)
    processor = models.CharField(max_length=255)
    num_cores = models.IntegerField()
    num_threads = models.IntegerField()
    total_ram = models.FloatField(default=0)
    used_ram = models.FloatField(default=0)
    available_ram = models.FloatField(default=0)
    storage_total = models.FloatField(default=0)
    storage_used = models.FloatField(default=0)
    storage_free = models.FloatField(default=0)
    last_updated = models.DateTimeField(auto_now=True)
    def __str__(self):
        return self.hostname


class Process(models.Model):
    host = models.ForeignKey(Host, on_delete=models.CASCADE)
    pid = models.IntegerField()
    name = models.CharField(max_length=255)
    cpu_usage = models.FloatField()
    memory_usage = models.FloatField()
    parent_pid = models.IntegerField()
    timestamp = models.DateTimeField()

    def __str__(self):
        return f"{self.name} ({self.pid})"
