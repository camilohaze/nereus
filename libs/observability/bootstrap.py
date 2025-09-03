from .error_handlers import setup_std_logging
from .exporter import export_trace
def init(service_name: str):
    logger = setup_std_logging(service_name)
    export_trace('service_boot', {'service': service_name})
    return logger
