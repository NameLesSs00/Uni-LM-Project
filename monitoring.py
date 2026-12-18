from threading import Lock
from prometheus_client import Counter, Histogram, start_http_server


OPERATIONS = Counter(
    "autoworth_operations_total",
    "Total application operations",
    ["operation", "status"]
)

LATENCY = Histogram(
    "autoworth_operation_duration_seconds",
    "Application operation duration",
    ["operation"]
)

for operation in ["prediction", "recommendation"]:
    for status in ["success", "error"]:
        OPERATIONS.labels(operation, status)

    LATENCY.labels(operation)


_started = False
_lock = Lock()


def start_monitoring():
    global _started

    with _lock:
        if not _started:
            start_http_server(8000, addr="0.0.0.0")
            _started = True


def monitor_call(operation, func, *args, **kwargs):
    with LATENCY.labels(operation).time():
        try:
            result = func(*args, **kwargs)

        except Exception:
            OPERATIONS.labels(operation, "error").inc()
            raise

        OPERATIONS.labels(operation, "success").inc()
        return result