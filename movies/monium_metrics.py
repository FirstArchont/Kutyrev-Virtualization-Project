import os
import time
import logging
logging.basicConfig(level=logging.DEBUG)
logging.getLogger("opentelemetry").setLevel(logging.DEBUG)
logging.getLogger("grpc").setLevel(logging.INFO)

logger = logging.getLogger(__name__)
_requests = _duration = _errors = None

try:
    from opentelemetry import metrics
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.metrics import MeterProvider
    from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
    from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter

    api_key = os.environ.get("MONIUM_API_KEY")
    if api_key:
        exporter = OTLPMetricExporter(
            endpoint="ingest.monium.yandex.cloud:443",
            insecure=False,
            headers={
                "authorization": "Api-Key " + api_key,
                "x-monium-project": "folder__b1ggvj65v9r5g7chn8b6",
                "x-monium-cluster": "production",
                "x-monium-service": "movie-time",
            },
        )
        reader = PeriodicExportingMetricReader(
            exporter, export_interval_millis=15000
        )
        provider = MeterProvider(
            resource=Resource.create({
                "service.name": "movie-time",
                "deployment.environment": "production",
                "cluster": "production",
                "service": "movie-time",
            }),
            metric_readers=[reader],
        )
        metrics.set_meter_provider(provider)
        meter = metrics.get_meter("movie-time")
        _requests = meter.create_counter(
            "movie_time_http_requests_total", unit="{request}"
        )
        _duration = meter.create_histogram(
            "movie_time_http_request_duration", unit="s"
        )
        _errors = meter.create_counter(
            "movie_time_http_errors_5xx_total", unit="{error}"
        )
        logger.info("Monium metrics exporter initialized; endpoint=ingest.monium.yandex.cloud:443")
    else:
        logger.warning("Monium API key is not configured")
except Exception:
    logger.exception("Could not initialize Monium metrics")


class MoniumMetricsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        started = time.perf_counter()
        response = self.get_response(request)
        elapsed = time.perf_counter() - started

        if _requests is not None:
            status = response.status_code
            attrs = {
                "http.request.method": request.method,
                "http.response.status_code": status,
            }
            _requests.add(1, attrs)
            _duration.record(elapsed, attrs)
            if status >= 500:
                _errors.add(1, attrs)

        return response
