import os
import time
import logging
logging.basicConfig(level=logging.DEBUG)
logging.getLogger("opentelemetry").setLevel(logging.DEBUG)
logging.getLogger("grpc").setLevel(logging.INFO)

logger = logging.getLogger(__name__)
_requests = _duration = _errors = None
_last_5xx_at = 0.0
_last_5xx_status = 500

try:
    from opentelemetry import metrics
    from opentelemetry.metrics import Observation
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

        def get_5xx_alarm(options):
            active = time.time() - _last_5xx_at < 60
            return [Observation(
                1 if active else 0,
                {"http.response.status_code": _last_5xx_status}
            )]

        meter.create_observable_gauge(
            "movie_time_http_5xx_alarm",
            callbacks=[get_5xx_alarm],
            description="HTTP 5xx alarm signal, active for 60 seconds"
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
        global _last_5xx_at, _last_5xx_status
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
                _last_5xx_at = time.time()
                _last_5xx_status = status

        return response
