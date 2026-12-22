from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import HistogramDataPoint, InMemoryMetricReader

reader = InMemoryMetricReader()
meter = MeterProvider(metric_readers=[reader]).get_meter("eventhub")
latency = meter.create_histogram("http.server.duration", unit="ms")
agent_latency = meter.create_histogram("eventhub.agent.duration", unit="ms")
tool_latency = meter.create_histogram("eventhub.tool.duration", unit="ms")


def metrics():
    snapshot = reader.get_metrics_data()
    if not snapshot:
        return []
    return [
        {
            "name": m.name,
            "labels": dict(point.attributes or {}),
            "count": point.count,
            "mean_ms": round(point.sum / point.count, 2),
            "max_ms": point.max,
        }
        for resource in snapshot.resource_metrics
        for scope in resource.scope_metrics
        for m in scope.metrics
        for point in m.data.data_points
        if isinstance(point, HistogramDataPoint) and point.count
    ]
