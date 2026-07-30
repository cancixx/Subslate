import psutil
try:
    import GPUtil
except ImportError:
    GPUtil = None

class TelemetryTracker:
    @staticmethod
    def get_stats():
        cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory().percent
        vram = 0.0
        if GPUtil:
            gpus = GPUtil.getGPUs()
            if gpus:
                vram = gpus[0].memoryUtil * 100
        return {"cpu": cpu, "ram": ram, "vram": vram}