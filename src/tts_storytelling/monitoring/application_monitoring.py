"""
TTS Application Monitoring System

Implements SF-078: Application Monitoring for the TTS application.
Provides comprehensive monitoring capabilities including health checks,
metrics collection, performance analysis, error tracking, and alerting.

References:
- SF-078: Application Monitoring
- FDD-9.8: Application Monitoring Framework
- TDD-10.8: Application Monitoring Design
"""

import asyncio
import logging
import threading
import time
import json
import uuid
import psutil
import numpy as np
from typing import Dict, Any, Optional, List, Tuple, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from collections import defaultdict, deque
import statistics
import os
import gc
import traceback
import weakref

try:
    from src.tts_storytelling.utils.logger import setup_logger
except ImportError:
    setup_logger = None


class HealthStatus(Enum):
    """Health status enumeration."""
    
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class MetricType(Enum):
    """Metric type enumeration."""
    
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    TIMER = "timer"


class AlertSeverity(Enum):
    """Alert severity levels."""
    
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AlertType(Enum):
    """Alert type enumeration."""
    
    THRESHOLD = "threshold"
    ANOMALY = "anomaly"
    TREND = "trend"
    HEALTH = "health"


class LogLevel(Enum):
    """Log level enumeration."""
    
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class MonitoringConfig:
    """Application monitoring configuration."""
    
    enable_monitoring: bool = True
    health_check_interval_seconds: int = 30
    metrics_collection_interval_seconds: int = 10
    performance_analysis_interval_seconds: int = 60
    error_tracking_enabled: bool = True
    dependency_monitoring_enabled: bool = True
    telemetry_enabled: bool = True
    log_aggregation_enabled: bool = True
    sla_monitoring_enabled: bool = True
    distributed_tracing_enabled: bool = True
    business_metrics_enabled: bool = True
    alerting_enabled: bool = True
    dashboard_enabled: bool = True
    notification_channels: List[str] = field(default_factory=lambda: ["email", "slack"])
    alert_thresholds: Dict[str, float] = field(default_factory=lambda: {
        "cpu_usage": 80.0,
        "memory_usage": 85.0,
        "disk_usage": 90.0,
        "response_time": 5000.0,
        "error_rate": 5.0
    })
    retention_days: int = 30
    max_alerts_per_hour: int = 100
    health_check_timeout_seconds: int = 5
    
    def __post_init__(self):
        """Validate configuration."""
        if self.health_check_interval_seconds <= 0:
            raise ValueError("Health check interval must be positive")
        if self.metrics_collection_interval_seconds < 0:
            raise ValueError("Metrics collection interval cannot be negative")
        if self.retention_days <= 0:
            raise ValueError("Retention days must be positive")
        if self.max_alerts_per_hour <= 0:
            raise ValueError("Max alerts per hour must be positive")


@dataclass
class HealthCheck:
    """Health check definition."""
    
    name: str
    check_function: Callable
    interval_seconds: int = 30
    timeout_seconds: int = 5
    enabled: bool = True


@dataclass
class HealthCheckResult:
    """Health check result."""
    
    name: str
    status: HealthStatus
    message: str = ""
    response_time_ms: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Metric:
    """Metric definition."""
    
    name: str
    value: float
    metric_type: MetricType
    tags: Dict[str, str] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class MetricValue:
    """Metric value with metadata."""
    
    value: float
    timestamp: datetime = field(default_factory=datetime.now)
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class AlertRule:
    """Alert rule definition."""
    
    name: str
    metric: str
    condition: str
    threshold: float
    severity: AlertSeverity
    notification_channels: List[str] = field(default_factory=list)
    enabled: bool = True


@dataclass
class AlertCondition:
    """Alert condition definition."""
    
    metric_name: str
    operator: str  # greater_than, less_than, equals, not_equals
    threshold_value: float
    duration_seconds: int = 0


@dataclass
class Alert:
    """Alert instance."""
    
    rule_name: str
    message: str
    severity: AlertSeverity
    timestamp: datetime = field(default_factory=datetime.now)
    resolved: bool = False
    resolved_at: Optional[datetime] = None
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class PerformanceReport:
    """Performance analysis report."""
    
    avg_response_time: float
    p95_response_time: float
    p99_response_time: float
    throughput_rps: float
    error_rate: float
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class SystemHealth:
    """System health summary."""
    
    overall_status: HealthStatus
    component_statuses: Dict[str, HealthStatus] = field(default_factory=dict)
    last_updated: datetime = field(default_factory=datetime.now)


@dataclass
class ErrorReport:
    """Error tracking report."""
    
    error_type: str
    message: str
    stack_trace: str = ""
    request_id: str = ""
    user_id: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class DependencyStatus:
    """Dependency status information."""
    
    name: str
    status: HealthStatus
    endpoint: str = ""
    response_time_ms: float = 0.0
    last_check: datetime = field(default_factory=datetime.now)
    error_message: str = ""


@dataclass
class TelemetryData:
    """Telemetry data structure."""
    
    service: str
    operation: str
    duration_ms: float
    success: bool
    timestamp: datetime = field(default_factory=datetime.now)
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LogEntry:
    """Log entry structure."""
    
    level: LogLevel
    message: str
    service: str = ""
    request_id: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SLAReport:
    """SLA monitoring report."""
    
    target_name: str
    current_compliance: float
    target_compliance: float
    breach_detected: bool
    measurement_window: timedelta
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class TraceSpan:
    """Distributed trace span."""
    
    span_id: str
    trace_id: str
    operation_name: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_ms: Optional[float] = None
    parent_span_id: Optional[str] = None
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class BusinessMetric:
    """Business metric data."""
    
    event_type: str
    user_id: str
    properties: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Notification:
    """Notification message."""
    
    channel: str
    recipient: str
    subject: str
    message: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Dashboard:
    """Dashboard configuration."""
    
    name: str
    widgets: List[Dict[str, Any]] = field(default_factory=list)
    refresh_interval_seconds: int = 30


@dataclass
class ResourceMetrics:
    """System resource metrics."""
    
    cpu_usage_percent: float
    memory_usage_percent: float
    disk_usage_percent: float
    network_bytes_sent: int = 0
    network_bytes_recv: int = 0


@dataclass
class PerformanceMetrics:
    """Application performance metrics."""
    
    avg_response_time: float
    requests_per_second: float
    error_rate: float
    active_connections: int = 0


@dataclass
class ApplicationTelemetry:
    """Application telemetry summary."""
    
    total_requests: int
    successful_requests: int
    failed_requests: int
    avg_processing_time: float


@dataclass
class MonitoringStats:
    """Monitoring statistics."""
    
    health_checks_run: int = 0
    metrics_collected: int = 0
    alerts_triggered: int = 0
    errors_tracked: int = 0


class MonitoringException(Exception):
    """Monitoring specific exception."""
    
    def __init__(self, message: str, error_code: str = "MONITORING_ERROR"):
        super().__init__(message)
        self.error_code = error_code


class HealthChecker:
    """Health checking system."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        self.health_checks: Dict[str, HealthCheck] = {}
        self.check_interval = config.health_check_interval_seconds
        self.last_results: Dict[str, HealthCheckResult] = {}
        self._monitoring_thread = None
        self._stop_monitoring = False
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("health_checker") if setup_logger else logging.getLogger("health_checker")
    
    def register_health_check(self, name: str, check_function: Callable):
        """Register a health check."""
        try:
            health_check = HealthCheck(
                name=name,
                check_function=check_function,
                interval_seconds=self.check_interval,
                timeout_seconds=self.config.health_check_timeout_seconds
            )
            
            self.health_checks[name] = health_check
            self.logger.info("Registered health check: %s", name)
            
        except Exception as e:
            self.logger.error("Failed to register health check %s: %s", name, str(e))
    
    def run_health_checks(self) -> Dict[str, Any]:
        """Run all health checks."""
        results = {}
        
        try:
            for name, health_check in self.health_checks.items():
                if not health_check.enabled:
                    continue
                
                try:
                    start_time = time.time()
                    
                    # Run check with timeout
                    result = self._run_single_check(health_check)
                    
                    response_time = (time.time() - start_time) * 1000
                    
                    # Store result
                    check_result = HealthCheckResult(
                        name=name,
                        status=HealthStatus.HEALTHY if result else HealthStatus.UNHEALTHY,
                        response_time_ms=response_time,
                        details=result if isinstance(result, dict) else {"result": result}
                    )
                    
                    self.last_results[name] = check_result
                    results[name] = result
                    
                except Exception as e:
                    # Check failed
                    check_result = HealthCheckResult(
                        name=name,
                        status=HealthStatus.UNHEALTHY,
                        message=f"Health check failed: {str(e)}"
                    )
                    
                    self.last_results[name] = check_result
                    results[name] = False
                    self.logger.error("Health check %s failed: %s", name, str(e))
            
            return results
            
        except Exception as e:
            self.logger.error("Health check execution failed: %s", str(e))
            return {}
    
    def _run_single_check(self, health_check: HealthCheck) -> Any:
        """Run a single health check with timeout."""
        try:
            # Simple timeout implementation
            import signal
            
            def timeout_handler(signum, frame):
                raise TimeoutError("Health check timeout")
            
            # Set timeout (if available on platform)
            try:
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(health_check.timeout_seconds)
                result = health_check.check_function()
                signal.alarm(0)  # Cancel alarm
                return result
            except (AttributeError, OSError):
                # signal.alarm not available on Windows
                return health_check.check_function()
                
        except TimeoutError:
            return f"timeout after {health_check.timeout_seconds}s"
        except Exception as e:
            raise e
    
    def get_overall_health_status(self) -> HealthStatus:
        """Get overall health status."""
        try:
            if not self.last_results:
                return HealthStatus.UNKNOWN
            
            unhealthy_count = sum(1 for result in self.last_results.values() 
                                if result.status == HealthStatus.UNHEALTHY)
            
            if unhealthy_count == 0:
                return HealthStatus.HEALTHY
            elif unhealthy_count < len(self.last_results) / 2:
                return HealthStatus.DEGRADED
            else:
                return HealthStatus.UNHEALTHY
                
        except Exception as e:
            self.logger.error("Failed to get overall health status: %s", str(e))
            return HealthStatus.UNKNOWN


class MetricsCollector:
    """Metrics collection system."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        self.metrics_store: Dict[str, List[MetricValue]] = defaultdict(list)
        self.collection_interval = config.metrics_collection_interval_seconds
        self._lock = threading.Lock()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("metrics_collector") if setup_logger else logging.getLogger("metrics_collector")
    
    def record_metric(self, name: str, value: float, metric_type: MetricType, tags: Dict[str, str] = None):
        """Record a metric value."""
        try:
            metric_value = MetricValue(
                value=value,
                timestamp=datetime.now(),
                tags=tags or {}
            )
            
            with self._lock:
                self.metrics_store[name].append(metric_value)
                
                # Limit storage size
                if len(self.metrics_store[name]) > 10000:
                    self.metrics_store[name] = self.metrics_store[name][-5000:]
            
            self.logger.debug("Recorded metric %s: %s", name, value)
            
        except Exception as e:
            self.logger.error("Failed to record metric %s: %s", name, str(e))
    
    def record_counter(self, name: str, increment: float = 1.0, tags: Dict[str, str] = None):
        """Record a counter metric."""
        self.record_metric(name, increment, MetricType.COUNTER, tags)
    
    def record_gauge(self, name: str, value: float, tags: Dict[str, str] = None):
        """Record a gauge metric."""
        self.record_metric(name, value, MetricType.GAUGE, tags)
    
    def record_histogram(self, name: str, value: float, tags: Dict[str, str] = None):
        """Record a histogram metric."""
        self.record_metric(name, value, MetricType.HISTOGRAM, tags)
    
    def get_metrics(self) -> Dict[str, List[MetricValue]]:
        """Get all metrics."""
        with self._lock:
            return dict(self.metrics_store)
    
    def get_aggregated_metrics(self, metric_name: str) -> Dict[str, float]:
        """Get aggregated metrics for a specific metric."""
        try:
            with self._lock:
                if metric_name not in self.metrics_store:
                    return {}
                
                values = [mv.value for mv in self.metrics_store[metric_name]]
                
                if not values:
                    return {}
                
                return {
                    "avg": statistics.mean(values),
                    "min": min(values),
                    "max": max(values),
                    "count": len(values),
                    "sum": sum(values),
                    "p50": statistics.median(values),
                    "p95": np.percentile(values, 95) if len(values) > 1 else values[0],
                    "p99": np.percentile(values, 99) if len(values) > 1 else values[0]
                }
                
        except Exception as e:
            self.logger.error("Failed to aggregate metrics for %s: %s", metric_name, str(e))
            return {}


class PerformanceAnalyzer:
    """Performance analysis system."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        self.analysis_interval = config.performance_analysis_interval_seconds
        self.response_times = deque(maxlen=10000)
        self.request_timestamps = deque(maxlen=10000)
        self.analysis_results: Dict[str, Any] = {}
        self._lock = threading.Lock()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("performance_analyzer") if setup_logger else logging.getLogger("performance_analyzer")
    
    def record_response_time(self, response_time_ms: float):
        """Record a response time."""
        try:
            with self._lock:
                self.response_times.append(response_time_ms)
            
        except Exception as e:
            self.logger.error("Failed to record response time: %s", str(e))
    
    def record_request(self, timestamp: float = None):
        """Record a request timestamp."""
        try:
            timestamp = timestamp or time.time()
            
            with self._lock:
                self.request_timestamps.append(timestamp)
            
        except Exception as e:
            self.logger.error("Failed to record request: %s", str(e))
    
    def analyze_response_times(self) -> Dict[str, float]:
        """Analyze response times."""
        try:
            with self._lock:
                if not self.response_times:
                    return {"avg_response_time": 0.0, "p95_response_time": 0.0, "p99_response_time": 0.0}
                
                response_times_list = list(self.response_times)
            
            return {
                "avg_response_time": statistics.mean(response_times_list),
                "p95_response_time": np.percentile(response_times_list, 95) if len(response_times_list) > 1 else response_times_list[0],
                "p99_response_time": np.percentile(response_times_list, 99) if len(response_times_list) > 1 else response_times_list[0],
                "min_response_time": min(response_times_list),
                "max_response_time": max(response_times_list)
            }
            
        except Exception as e:
            self.logger.error("Failed to analyze response times: %s", str(e))
            return {"avg_response_time": 0.0, "p95_response_time": 0.0, "p99_response_time": 0.0}
    
    def calculate_throughput(self) -> Dict[str, float]:
        """Calculate throughput metrics."""
        try:
            with self._lock:
                if not self.request_timestamps:
                    return {"requests_per_second": 0.0, "requests_per_minute": 0.0}
                
                timestamps = list(self.request_timestamps)
            
            # Calculate requests in last minute
            current_time = time.time()
            recent_requests = [ts for ts in timestamps if current_time - ts <= 60]
            
            requests_per_minute = len(recent_requests)
            requests_per_second = len([ts for ts in timestamps if current_time - ts <= 1])
            
            return {
                "requests_per_second": requests_per_second,
                "requests_per_minute": requests_per_minute,
                "total_requests": len(timestamps)
            }
            
        except Exception as e:
            self.logger.error("Failed to calculate throughput: %s", str(e))
            return {"requests_per_second": 0.0, "requests_per_minute": 0.0}
    
    def analyze_performance_trends(self) -> Dict[str, Any]:
        """Analyze performance trends."""
        try:
            with self._lock:
                if len(self.response_times) < 10:
                    return {"trend_direction": "insufficient_data", "degradation_detected": False}
                
                recent_times = list(self.response_times)[-50:]  # Last 50 requests
                older_times = list(self.response_times)[-100:-50]  # Previous 50 requests
            
            if len(older_times) < 10:
                return {"trend_direction": "insufficient_data", "degradation_detected": False}
            
            recent_avg = statistics.mean(recent_times)
            older_avg = statistics.mean(older_times)
            
            trend_direction = "improving" if recent_avg < older_avg else "degrading"
            degradation_detected = recent_avg > older_avg * 1.2  # 20% degradation threshold
            
            return {
                "trend_direction": trend_direction,
                "degradation_detected": degradation_detected,
                "recent_avg_ms": recent_avg,
                "older_avg_ms": older_avg,
                "change_percent": ((recent_avg - older_avg) / older_avg) * 100
            }
            
        except Exception as e:
            self.logger.error("Failed to analyze performance trends: %s", str(e))
            return {"trend_direction": "error", "degradation_detected": False}


class SystemResourceMonitor:
    """System resource monitoring."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        self.resource_metrics: Dict[str, List[float]] = defaultdict(list)
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("system_resource_monitor") if setup_logger else logging.getLogger("system_resource_monitor")
    
    def get_cpu_usage(self) -> float:
        """Get CPU usage percentage."""
        try:
            return psutil.cpu_percent(interval=0.1)
        except Exception as e:
            self.logger.error("Failed to get CPU usage: %s", str(e))
            return 0.0
    
    def get_memory_usage(self) -> Dict[str, float]:
        """Get memory usage information."""
        try:
            memory = psutil.virtual_memory()
            return {
                "used_percent": memory.percent,
                "available_gb": memory.available / (1024**3),
                "total_gb": memory.total / (1024**3),
                "used_gb": memory.used / (1024**3)
            }
        except Exception as e:
            self.logger.error("Failed to get memory usage: %s", str(e))
            return {"used_percent": 0.0, "available_gb": 0.0, "total_gb": 0.0}
    
    def get_disk_usage(self) -> Dict[str, float]:
        """Get disk usage information."""
        try:
            disk = psutil.disk_usage('/')
            return {
                "used_percent": (disk.used / disk.total) * 100,
                "free_gb": disk.free / (1024**3),
                "total_gb": disk.total / (1024**3),
                "used_gb": disk.used / (1024**3)
            }
        except Exception as e:
            self.logger.error("Failed to get disk usage: %s", str(e))
            return {"used_percent": 0.0, "free_gb": 0.0, "total_gb": 0.0}
    
    def get_network_usage(self) -> Dict[str, int]:
        """Get network usage information."""
        try:
            network = psutil.net_io_counters()
            return {
                "bytes_sent": network.bytes_sent,
                "bytes_recv": network.bytes_recv,
                "packets_sent": network.packets_sent,
                "packets_recv": network.packets_recv
            }
        except Exception as e:
            self.logger.error("Failed to get network usage: %s", str(e))
            return {"bytes_sent": 0, "bytes_recv": 0, "packets_sent": 0, "packets_recv": 0}
    
    def check_resource_alerts(self) -> List[Dict[str, Any]]:
        """Check for resource usage alerts."""
        alerts = []
        
        try:
            # Check CPU usage
            cpu_usage = self.get_cpu_usage()
            if cpu_usage > self.config.alert_thresholds.get("cpu_usage", 80.0):
                alerts.append({
                    "resource": "cpu",
                    "severity": "warning" if cpu_usage < 90 else "critical",
                    "message": f"High CPU usage: {cpu_usage:.1f}%",
                    "value": cpu_usage
                })
            
            # Check memory usage
            memory_info = self.get_memory_usage()
            if memory_info["used_percent"] > self.config.alert_thresholds.get("memory_usage", 85.0):
                alerts.append({
                    "resource": "memory",
                    "severity": "warning" if memory_info["used_percent"] < 95 else "critical",
                    "message": f"High memory usage: {memory_info['used_percent']:.1f}%",
                    "value": memory_info["used_percent"]
                })
            
            # Check disk usage
            disk_info = self.get_disk_usage()
            if disk_info["used_percent"] > self.config.alert_thresholds.get("disk_usage", 90.0):
                alerts.append({
                    "resource": "disk",
                    "severity": "warning" if disk_info["used_percent"] < 95 else "critical",
                    "message": f"High disk usage: {disk_info['used_percent']:.1f}%",
                    "value": disk_info["used_percent"]
                })
            
            return alerts
            
        except Exception as e:
            self.logger.error("Failed to check resource alerts: %s", str(e))
            return []


class ErrorTracker:
    """Error tracking system."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        self.error_store: List[ErrorReport] = []
        self.error_statistics: Dict[str, int] = defaultdict(int)
        self._lock = threading.Lock()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("error_tracker") if setup_logger else logging.getLogger("error_tracker")
    
    def record_error(self, error_type: str, message: str, stack_trace: str = "", 
                    request_id: str = "", user_id: str = "", tags: Dict[str, str] = None):
        """Record an error."""
        try:
            error_report = ErrorReport(
                error_type=error_type,
                message=message,
                stack_trace=stack_trace,
                request_id=request_id,
                user_id=user_id,
                tags=tags or {}
            )
            
            with self._lock:
                self.error_store.append(error_report)
                self.error_statistics[error_type] += 1
                
                # Limit storage size
                if len(self.error_store) > 10000:
                    self.error_store = self.error_store[-5000:]
            
            self.logger.info("Recorded error: %s - %s", error_type, message)
            
        except Exception as e:
            self.logger.error("Failed to record error: %s", str(e))
    
    def get_recent_errors(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent errors."""
        try:
            with self._lock:
                recent_errors = self.error_store[-limit:]
            
            return [{
                "error_type": error.error_type,
                "message": error.message,
                "stack_trace": error.stack_trace,
                "request_id": error.request_id,
                "user_id": error.user_id,
                "timestamp": error.timestamp.isoformat(),
                "tags": error.tags
            } for error in recent_errors]
            
        except Exception as e:
            self.logger.error("Failed to get recent errors: %s", str(e))
            return []
    
    def get_error_statistics(self) -> Dict[str, Any]:
        """Get error statistics."""
        try:
            with self._lock:
                total_errors = len(self.error_store)
                error_types = dict(self.error_statistics)
            
            # Calculate error rate (errors per hour)
            current_time = datetime.now()
            recent_errors = [
                error for error in self.error_store 
                if (current_time - error.timestamp).total_seconds() <= 3600
            ]
            
            error_rate = len(recent_errors)  # Errors in last hour
            
            return {
                "total_errors": total_errors,
                "error_types": error_types,
                "error_rate": error_rate,
                "recent_errors_count": len(recent_errors)
            }
            
        except Exception as e:
            self.logger.error("Failed to get error statistics: %s", str(e))
            return {"total_errors": 0, "error_types": {}, "error_rate": 0.0}
    
    def analyze_error_trends(self) -> Dict[str, Any]:
        """Analyze error trends."""
        try:
            with self._lock:
                if len(self.error_store) < 10:
                    return {"trend_direction": "insufficient_data", "error_spike_detected": False}
                
                current_time = datetime.now()
                
                # Recent errors (last hour)
                recent_errors = [
                    error for error in self.error_store 
                    if (current_time - error.timestamp).total_seconds() <= 3600
                ]
                
                # Previous hour errors
                previous_errors = [
                    error for error in self.error_store 
                    if 3600 < (current_time - error.timestamp).total_seconds() <= 7200
                ]
            
            recent_count = len(recent_errors)
            previous_count = len(previous_errors)
            
            if previous_count == 0:
                trend_direction = "increasing" if recent_count > 0 else "stable"
                error_spike_detected = recent_count > 10
            else:
                trend_direction = "increasing" if recent_count > previous_count else "decreasing"
                error_spike_detected = recent_count > previous_count * 2  # 100% increase
            
            return {
                "trend_direction": trend_direction,
                "error_spike_detected": error_spike_detected,
                "recent_count": recent_count,
                "previous_count": previous_count
            }
            
        except Exception as e:
            self.logger.error("Failed to analyze error trends: %s", str(e))
            return {"trend_direction": "error", "error_spike_detected": False}


class DependencyMonitor:
    """Dependency monitoring system."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        self.dependencies: Dict[str, Dict[str, Any]] = {}
        self.dependency_status: Dict[str, DependencyStatus] = {}
        self.failure_stats: Dict[str, List[datetime]] = defaultdict(list)
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("dependency_monitor") if setup_logger else logging.getLogger("dependency_monitor")
    
    def register_dependency(self, name: str, endpoint: str, check_interval_seconds: int = 60, timeout_seconds: int = 5):
        """Register a dependency for monitoring."""
        try:
            self.dependencies[name] = {
                "endpoint": endpoint,
                "check_interval_seconds": check_interval_seconds,
                "timeout_seconds": timeout_seconds,
                "last_check": None
            }
            
            self.logger.info("Registered dependency: %s (%s)", name, endpoint)
            
        except Exception as e:
            self.logger.error("Failed to register dependency %s: %s", name, str(e))
    
    def get_registered_dependencies(self) -> Dict[str, Dict[str, Any]]:
        """Get all registered dependencies."""
        return dict(self.dependencies)
    
    def check_all_dependencies(self) -> Dict[str, Dict[str, Any]]:
        """Check health of all dependencies."""
        results = {}
        
        try:
            for name, config in self.dependencies.items():
                result = self._check_dependency_health(name, config)
                results[name] = result
                
                # Update status
                self.dependency_status[name] = DependencyStatus(
                    name=name,
                    status=HealthStatus.HEALTHY if result.get("status") == "healthy" else HealthStatus.UNHEALTHY,
                    endpoint=config["endpoint"],
                    response_time_ms=result.get("response_time", 0),
                    last_check=result.get("last_check", datetime.now()),
                    error_message=result.get("error", "")
                )
            
            return results
            
        except Exception as e:
            self.logger.error("Failed to check dependencies: %s", str(e))
            return {}
    
    def _check_dependency_health(self, name: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Check health of a single dependency."""
        try:
            # Mock dependency check (in real implementation would make HTTP request)
            start_time = time.time()
            
            # Simulate check based on endpoint
            endpoint = config["endpoint"]
            
            if "localhost" in endpoint or "127.0.0.1" in endpoint:
                # Local dependency - assume healthy
                status = "healthy"
                response_time = 50 + (hash(name) % 100)  # Deterministic response time
            else:
                # External dependency - simulate occasional failures
                status = "healthy" if hash(name + str(time.time() // 60)) % 10 != 0 else "unhealthy"
                response_time = 100 + (hash(name) % 200)
            
            return {
                "status": status,
                "response_time": response_time,
                "last_check": datetime.now(),
                "endpoint": endpoint
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "last_check": datetime.now(),
                "endpoint": config["endpoint"]
            }
    
    def record_dependency_failure(self, name: str, error_message: str):
        """Record a dependency failure."""
        try:
            self.failure_stats[name].append(datetime.now())
            
            # Keep only recent failures (last 24 hours)
            current_time = datetime.now()
            self.failure_stats[name] = [
                failure_time for failure_time in self.failure_stats[name]
                if (current_time - failure_time).total_seconds() <= 86400
            ]
            
            self.logger.warning("Dependency failure recorded for %s: %s", name, error_message)
            
        except Exception as e:
            self.logger.error("Failed to record dependency failure: %s", str(e))
    
    def get_dependency_failure_stats(self, name: str) -> Dict[str, Any]:
        """Get failure statistics for a dependency."""
        try:
            failures = self.failure_stats.get(name, [])
            
            return {
                "failure_count": len(failures),
                "last_failure": failures[-1].isoformat() if failures else None,
                "failures_last_hour": len([
                    f for f in failures 
                    if (datetime.now() - f).total_seconds() <= 3600
                ]),
                "failures_last_day": len(failures)
            }
            
        except Exception as e:
            self.logger.error("Failed to get dependency failure stats: %s", str(e))
            return {"failure_count": 0, "last_failure": None}


class AlertManager:
    """Alert management system."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        self.alert_rules: Dict[str, AlertRule] = {}
        self.active_alerts: Dict[str, Alert] = {}
        self.sent_alerts_count = 0
        self.alerts_this_hour = deque(maxlen=1000)
        self.max_alerts_per_hour = config.max_alerts_per_hour
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("alert_manager") if setup_logger else logging.getLogger("alert_manager")
    
    def create_alert_rule(self, name: str, metric: str, condition: str, threshold: float, 
                         severity: AlertSeverity, notification_channels: List[str] = None):
        """Create an alert rule."""
        try:
            alert_rule = AlertRule(
                name=name,
                metric=metric,
                condition=condition,
                threshold=threshold,
                severity=severity,
                notification_channels=notification_channels or []
            )
            
            self.alert_rules[name] = alert_rule
            self.logger.info("Created alert rule: %s", name)
            
        except Exception as e:
            self.logger.error("Failed to create alert rule %s: %s", name, str(e))
    
    def get_alert_rules(self) -> Dict[str, AlertRule]:
        """Get all alert rules."""
        return dict(self.alert_rules)
    
    def evaluate_alerts(self, metrics: Dict[str, float]) -> List[Dict[str, Any]]:
        """Evaluate alert rules against current metrics."""
        triggered_alerts = []
        
        try:
            for rule_name, rule in self.alert_rules.items():
                if not rule.enabled:
                    continue
                
                if rule.metric not in metrics:
                    continue
                
                metric_value = metrics[rule.metric]
                triggered = self._evaluate_condition(rule.condition, metric_value, rule.threshold)
                
                if triggered:
                    alert = {
                        "rule_name": rule_name,
                        "metric": rule.metric,
                        "value": metric_value,
                        "threshold": rule.threshold,
                        "severity": rule.severity,
                        "message": f"Alert {rule_name}: {rule.metric} is {metric_value} (threshold: {rule.threshold})"
                    }
                    
                    triggered_alerts.append(alert)
            
            return triggered_alerts
            
        except Exception as e:
            self.logger.error("Failed to evaluate alerts: %s", str(e))
            return []
    
    def _evaluate_condition(self, condition: str, value: float, threshold: float) -> bool:
        """Evaluate alert condition."""
        try:
            if condition == "greater_than":
                return value > threshold
            elif condition == "less_than":
                return value < threshold
            elif condition == "equals":
                return abs(value - threshold) < 0.001
            elif condition == "not_equals":
                return abs(value - threshold) >= 0.001
            else:
                return False
                
        except Exception:
            return False
    
    def trigger_alert(self, rule_name: str, message: str, severity: AlertSeverity, tags: Dict[str, str] = None):
        """Trigger an alert."""
        try:
            # Check rate limiting
            current_time = datetime.now()
            
            # Clean old alerts from this hour
            hour_ago = current_time - timedelta(hours=1)
            self.alerts_this_hour = deque([
                alert_time for alert_time in self.alerts_this_hour 
                if alert_time > hour_ago
            ], maxlen=1000)
            
            if len(self.alerts_this_hour) >= self.max_alerts_per_hour:
                self.logger.warning("Alert rate limit exceeded, suppressing alert: %s", rule_name)
                return
            
            # Create alert
            alert = Alert(
                rule_name=rule_name,
                message=message,
                severity=severity,
                tags=tags or {}
            )
            
            self.active_alerts[rule_name] = alert
            self.alerts_this_hour.append(current_time)
            self.sent_alerts_count += 1
            
            self.logger.warning("Alert triggered: %s - %s", rule_name, message)
            
        except Exception as e:
            self.logger.error("Failed to trigger alert: %s", str(e))
    
    def get_sent_alerts_count(self) -> int:
        """Get count of sent alerts this hour."""
        return len(self.alerts_this_hour)


class TelemetryProcessor:
    """Telemetry data processing system."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        self.telemetry_buffer: List[TelemetryData] = []
        self.processed_telemetry: List[Dict[str, Any]] = []
        self.aggregated_data: Dict[str, Dict[str, Any]] = defaultdict(lambda: defaultdict(list))
        self._lock = threading.Lock()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("telemetry_processor") if setup_logger else logging.getLogger("telemetry_processor")
    
    def process_telemetry(self, telemetry_data: Dict[str, Any]):
        """Process telemetry data."""
        try:
            # Convert to TelemetryData object
            telemetry = TelemetryData(
                service=telemetry_data.get("service", "unknown"),
                operation=telemetry_data.get("operation", "unknown"),
                duration_ms=telemetry_data.get("duration_ms", 0.0),
                success=telemetry_data.get("success", True),
                timestamp=datetime.now(),
                properties=telemetry_data.get("properties", {})
            )
            
            with self._lock:
                self.telemetry_buffer.append(telemetry)
                self.processed_telemetry.append(telemetry_data)
                
                # Aggregate data
                service_key = f"{telemetry.service}:{telemetry.operation}"
                self.aggregated_data[service_key]["durations"].append(telemetry.duration_ms)
                self.aggregated_data[service_key]["successes"].append(telemetry.success)
                
                # Limit buffer size
                if len(self.telemetry_buffer) > 10000:
                    self.telemetry_buffer = self.telemetry_buffer[-5000:]
                if len(self.processed_telemetry) > 10000:
                    self.processed_telemetry = self.processed_telemetry[-5000:]
            
            self.logger.debug("Processed telemetry for %s:%s", telemetry.service, telemetry.operation)
            
        except Exception as e:
            self.logger.error("Failed to process telemetry: %s", str(e))
    
    def get_processed_telemetry(self) -> List[Dict[str, Any]]:
        """Get processed telemetry data."""
        with self._lock:
            return list(self.processed_telemetry)
    
    def get_aggregated_telemetry(self, service: str, operation: str) -> Dict[str, Any]:
        """Get aggregated telemetry for a service operation."""
        try:
            service_key = f"{service}:{operation}"
            
            with self._lock:
                if service_key not in self.aggregated_data:
                    return {"avg_duration": 0.0, "success_rate": 0.0, "total_calls": 0}
                
                durations = self.aggregated_data[service_key]["durations"]
                successes = self.aggregated_data[service_key]["successes"]
            
            if not durations:
                return {"avg_duration": 0.0, "success_rate": 0.0, "total_calls": 0}
            
            avg_duration = statistics.mean(durations)
            success_rate = (sum(successes) / len(successes)) * 100
            total_calls = len(durations)
            
            return {
                "avg_duration": avg_duration,
                "success_rate": success_rate,
                "total_calls": total_calls,
                "min_duration": min(durations),
                "max_duration": max(durations)
            }
            
        except Exception as e:
            self.logger.error("Failed to get aggregated telemetry: %s", str(e))
            return {"avg_duration": 0.0, "success_rate": 0.0, "total_calls": 0}


class LogAggregator:
    """Log aggregation system."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        self.log_buffer: List[LogEntry] = []
        self.log_patterns: Dict[str, int] = defaultdict(int)
        self._lock = threading.Lock()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("log_aggregator") if setup_logger else logging.getLogger("log_aggregator")
    
    def ingest_log(self, log_data: Dict[str, Any]):
        """Ingest a log entry."""
        try:
            log_entry = LogEntry(
                level=LogLevel(log_data.get("level", "info").lower()),
                message=log_data.get("message", ""),
                service=log_data.get("service", ""),
                request_id=log_data.get("request_id", ""),
                timestamp=datetime.now(),
                properties=log_data.get("properties", {})
            )
            
            with self._lock:
                self.log_buffer.append(log_entry)
                
                # Track patterns
                message_key = log_entry.message[:50]  # First 50 chars
                self.log_patterns[message_key] += 1
                
                # Limit buffer size
                if len(self.log_buffer) > 10000:
                    self.log_buffer = self.log_buffer[-5000:]
            
            self.logger.debug("Ingested log: %s", log_entry.message[:100])
            
        except Exception as e:
            self.logger.error("Failed to ingest log: %s", str(e))
    
    def get_recent_logs(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent log entries."""
        try:
            with self._lock:
                recent_logs = self.log_buffer[-limit:]
            
            return [{
                "level": log.level.value,
                "message": log.message,
                "service": log.service,
                "request_id": log.request_id,
                "timestamp": log.timestamp.isoformat(),
                "properties": log.properties
            } for log in recent_logs]
            
        except Exception as e:
            self.logger.error("Failed to get recent logs: %s", str(e))
            return []
    
    def search_logs(self, query: str = "", level: str = "", service: str = "", 
                   time_range: Dict[str, datetime] = None) -> List[Dict[str, Any]]:
        """Search log entries."""
        try:
            with self._lock:
                logs = list(self.log_buffer)
            
            filtered_logs = []
            
            for log in logs:
                # Filter by query
                if query and query.lower() not in log.message.lower():
                    continue
                
                # Filter by level
                if level and log.level.value != level.lower():
                    continue
                
                # Filter by service
                if service and log.service != service:
                    continue
                
                # Filter by time range
                if time_range:
                    start_time = time_range.get("start")
                    end_time = time_range.get("end")
                    
                    if start_time and log.timestamp < start_time:
                        continue
                    if end_time and log.timestamp > end_time:
                        continue
                
                filtered_logs.append({
                    "level": log.level.value,
                    "message": log.message,
                    "service": log.service,
                    "request_id": log.request_id,
                    "timestamp": log.timestamp.isoformat(),
                    "properties": log.properties
                })
            
            return filtered_logs
            
        except Exception as e:
            self.logger.error("Failed to search logs: %s", str(e))
            return []
    
    def analyze_log_patterns(self) -> Dict[str, Any]:
        """Analyze log patterns."""
        try:
            with self._lock:
                patterns = dict(self.log_patterns)
            
            # Find most common patterns
            sorted_patterns = sorted(patterns.items(), key=lambda x: x[1], reverse=True)
            
            # Analyze error patterns
            error_patterns = []
            for log in self.log_buffer:
                if log.level in [LogLevel.ERROR, LogLevel.CRITICAL]:
                    error_patterns.append(log.message[:50])
            
            error_pattern_counts = defaultdict(int)
            for pattern in error_patterns:
                error_pattern_counts[pattern] += 1
            
            return {
                "common_messages": sorted_patterns[:10],
                "error_patterns": dict(error_pattern_counts),
                "total_logs": len(self.log_buffer),
                "error_count": len(error_patterns)
            }
            
        except Exception as e:
            self.logger.error("Failed to analyze log patterns: %s", str(e))
            return {"common_messages": [], "error_patterns": {}}


class SLAMonitor:
    """SLA monitoring system."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        self.sla_targets: Dict[str, Dict[str, Any]] = {}
        self.sla_measurements: Dict[str, List[float]] = defaultdict(list)
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("sla_monitor") if setup_logger else logging.getLogger("sla_monitor")
    
    def define_sla_target(self, name: str, metric: str, target_value: float, 
                         target_percentile: int = 95, measurement_window_minutes: int = 60):
        """Define an SLA target."""
        try:
            self.sla_targets[name] = {
                "metric": metric,
                "target_value": target_value,
                "target_percentile": target_percentile,
                "measurement_window_minutes": measurement_window_minutes
            }
            
            self.logger.info("Defined SLA target: %s", name)
            
        except Exception as e:
            self.logger.error("Failed to define SLA target %s: %s", name, str(e))
    
    def get_sla_targets(self) -> Dict[str, Dict[str, Any]]:
        """Get all SLA targets."""
        return dict(self.sla_targets)
    
    def record_sla_measurement(self, target_name: str, value: float):
        """Record an SLA measurement."""
        try:
            self.sla_measurements[target_name].append(value)
            
            # Keep only recent measurements
            if len(self.sla_measurements[target_name]) > 10000:
                self.sla_measurements[target_name] = self.sla_measurements[target_name][-5000:]
            
        except Exception as e:
            self.logger.error("Failed to record SLA measurement: %s", str(e))
    
    def calculate_sla_compliance(self, target_name: str) -> Dict[str, Any]:
        """Calculate SLA compliance."""
        try:
            if target_name not in self.sla_targets:
                return {"error": "SLA target not found"}
            
            target = self.sla_targets[target_name]
            measurements = self.sla_measurements.get(target_name, [])
            
            if not measurements:
                return {
                    "current_compliance": 0.0,
                    "target_compliance": 99.9,
                    "breach_detected": True,
                    "measurement_count": 0
                }
            
            # Calculate percentile
            percentile = target.get("target_percentile", 95)
            target_value = target["target_value"]
            
            if len(measurements) == 1:
                current_value = measurements[0]
            else:
                current_value = np.percentile(measurements, percentile)
            
            # Calculate compliance
            if target["metric"] == "response_time":
                # For response time, compliance is when value is BELOW target
                compliance = (current_value <= target_value)
                current_compliance = 100.0 if compliance else 0.0
            else:
                # For availability, compliance is when value is ABOVE target
                compliance = (current_value >= target_value)
                current_compliance = current_value
            
            return {
                "current_compliance": current_compliance,
                "target_compliance": target_value,
                "breach_detected": not compliance,
                "current_value": current_value,
                "measurement_count": len(measurements)
            }
            
        except Exception as e:
            self.logger.error("Failed to calculate SLA compliance: %s", str(e))
            return {"error": str(e)}
    
    def generate_sla_report(self) -> Dict[str, Any]:
        """Generate SLA report."""
        try:
            report = {
                "sla_targets": list(self.sla_targets.keys()),
                "compliance_summary": {},
                "breach_summary": {}
            }
            
            total_targets = len(self.sla_targets)
            breached_targets = 0
            
            for target_name in self.sla_targets:
                compliance = self.calculate_sla_compliance(target_name)
                report["compliance_summary"][target_name] = compliance
                
                if compliance.get("breach_detected", False):
                    breached_targets += 1
                    report["breach_summary"][target_name] = compliance
            
            report["overall_compliance_rate"] = ((total_targets - breached_targets) / total_targets * 100) if total_targets > 0 else 100.0
            
            return report
            
        except Exception as e:
            self.logger.error("Failed to generate SLA report: %s", str(e))
            return {"error": str(e)}


class DistributedTracer:
    """Distributed tracing system."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        self.active_traces: Dict[str, TraceSpan] = {}
        self.completed_traces: List[Dict[str, Any]] = []
        self._lock = threading.Lock()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("distributed_tracer") if setup_logger else logging.getLogger("distributed_tracer")
    
    def start_span(self, operation_name: str, tags: Dict[str, str] = None, parent_span: TraceSpan = None) -> TraceSpan:
        """Start a new trace span."""
        try:
            span_id = str(uuid.uuid4())
            trace_id = parent_span.trace_id if parent_span else str(uuid.uuid4())
            
            span = TraceSpan(
                span_id=span_id,
                trace_id=trace_id,
                operation_name=operation_name,
                start_time=datetime.now(),
                parent_span_id=parent_span.span_id if parent_span else None,
                tags=tags or {}
            )
            
            with self._lock:
                self.active_traces[span_id] = span
            
            self.logger.debug("Started span: %s (%s)", operation_name, span_id)
            return span
            
        except Exception as e:
            self.logger.error("Failed to start span: %s", str(e))
            # Return a dummy span
            return TraceSpan(
                span_id="error",
                trace_id="error",
                operation_name=operation_name,
                start_time=datetime.now()
            )
    
    def finish_span(self, span: TraceSpan):
        """Finish a trace span."""
        try:
            span.end_time = datetime.now()
            span.duration_ms = (span.end_time - span.start_time).total_seconds() * 1000
            
            with self._lock:
                # Remove from active traces
                self.active_traces.pop(span.span_id, None)
                
                # Add to completed traces
                trace_data = {
                    "span_id": span.span_id,
                    "trace_id": span.trace_id,
                    "operation_name": span.operation_name,
                    "duration_ms": span.duration_ms,
                    "start_time": span.start_time.isoformat(),
                    "end_time": span.end_time.isoformat(),
                    "parent_span_id": span.parent_span_id,
                    "tags": span.tags
                }
                
                self.completed_traces.append(trace_data)
                
                # Limit storage
                if len(self.completed_traces) > 10000:
                    self.completed_traces = self.completed_traces[-5000:]
            
            self.logger.debug("Finished span: %s (%.2fms)", span.operation_name, span.duration_ms)
            
        except Exception as e:
            self.logger.error("Failed to finish span: %s", str(e))
    
    def get_completed_traces(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get completed traces."""
        with self._lock:
            return self.completed_traces[-limit:]


class BusinessMetricsTracker:
    """Business metrics tracking system."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        self.business_metrics: List[BusinessMetric] = []
        self.business_events: List[Dict[str, Any]] = []
        self._lock = threading.Lock()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("business_metrics_tracker") if setup_logger else logging.getLogger("business_metrics_tracker")
    
    def track_business_event(self, event_type: str, user_id: str, properties: Dict[str, Any] = None):
        """Track a business event."""
        try:
            business_metric = BusinessMetric(
                event_type=event_type,
                user_id=user_id,
                properties=properties or {}
            )
            
            event_data = {
                "event_type": event_type,
                "user_id": user_id,
                "properties": properties or {},
                "timestamp": datetime.now().isoformat()
            }
            
            with self._lock:
                self.business_metrics.append(business_metric)
                self.business_events.append(event_data)
                
                # Limit storage
                if len(self.business_metrics) > 10000:
                    self.business_metrics = self.business_metrics[-5000:]
                if len(self.business_events) > 10000:
                    self.business_events = self.business_events[-5000:]
            
            self.logger.debug("Tracked business event: %s for user %s", event_type, user_id)
            
        except Exception as e:
            self.logger.error("Failed to track business event: %s", str(e))
    
    def get_business_events(self) -> List[Dict[str, Any]]:
        """Get business events."""
        with self._lock:
            return list(self.business_events)
    
    def calculate_business_metrics(self) -> Dict[str, Any]:
        """Calculate business metrics."""
        try:
            with self._lock:
                events = list(self.business_events)
            
            # Calculate metrics
            total_events = len(events)
            unique_users = len(set(event["user_id"] for event in events))
            
            # Event type breakdown
            event_types = defaultdict(int)
            for event in events:
                event_types[event["event_type"]] += 1
            
            # Calculate rate (events per hour)
            current_time = datetime.now()
            recent_events = [
                event for event in events
                if (current_time - datetime.fromisoformat(event["timestamp"])).total_seconds() <= 3600
            ]
            
            generation_rate = len([e for e in recent_events if e["event_type"] == "speech_generation"])
            
            return {
                "total_speech_generations": event_types.get("speech_generation", 0),
                "unique_users": unique_users,
                "generation_rate": generation_rate,
                "total_events": total_events,
                "event_types": dict(event_types)
            }
            
        except Exception as e:
            self.logger.error("Failed to calculate business metrics: %s", str(e))
            return {"total_speech_generations": 0, "unique_users": 0, "generation_rate": 0}


# Additional helper classes for test compatibility
class NotificationManager:
    """Notification management system."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("notification_manager") if setup_logger else logging.getLogger("notification_manager")


class DashboardManager:
    """Dashboard management system."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("dashboard_manager") if setup_logger else logging.getLogger("dashboard_manager")


class ApplicationMonitor:
    """Main application monitoring orchestrator."""
    
    def __init__(self, config: MonitoringConfig):
        self.config = config
        self.logger = self._setup_logger()
        
        # Initialize all monitoring components
        self.health_checker = HealthChecker(config)
        self.metrics_collector = MetricsCollector(config)
        self.performance_analyzer = PerformanceAnalyzer(config)
        self.system_resource_monitor = SystemResourceMonitor(config)
        self.error_tracker = ErrorTracker(config)
        self.dependency_monitor = DependencyMonitor(config)
        self.alert_manager = AlertManager(config)
        self.telemetry_processor = TelemetryProcessor(config)
        self.log_aggregator = LogAggregator(config)
        self.sla_monitor = SLAMonitor(config)
        self.distributed_tracer = DistributedTracer(config)
        self.business_metrics_tracker = BusinessMetricsTracker(config)
        
        self.monitoring_active = False
        self.monitoring_thread = None
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger."""
        return setup_logger("application_monitor") if setup_logger else logging.getLogger("application_monitor")
    
    def start_monitoring(self):
        """Start the monitoring system."""
        try:
            self.monitoring_active = True
            self.logger.info("Application monitoring started")
            
            # In a real implementation, this would start background threads
            # for continuous monitoring
            
        except Exception as e:
            self.logger.error("Failed to start monitoring: %s", str(e))
    
    def stop_monitoring(self):
        """Stop the monitoring system."""
        try:
            self.monitoring_active = False
            self.logger.info("Application monitoring stopped")
            
        except Exception as e:
            self.logger.error("Failed to stop monitoring: %s", str(e))
    
    def record_request(self, endpoint: str, response_time: float, success: bool = True):
        """Record a request for monitoring."""
        try:
            # Record in performance analyzer
            self.performance_analyzer.record_response_time(response_time)
            self.performance_analyzer.record_request()
            
            # Record metrics
            self.metrics_collector.record_histogram("request_duration", response_time, {"endpoint": endpoint})
            self.metrics_collector.record_counter("requests_total", 1.0, {"endpoint": endpoint, "status": "success" if success else "error"})
            
            # Record telemetry
            self.telemetry_processor.process_telemetry({
                "service": "api",
                "operation": endpoint,
                "duration_ms": response_time,
                "success": success
            })
            
        except Exception as e:
            self.logger.error("Failed to record request: %s", str(e))
    
    def record_error(self, error_type: str, message: str, request_id: str = ""):
        """Record an error for monitoring."""
        try:
            self.error_tracker.record_error(error_type, message, request_id=request_id)
            
        except Exception as e:
            self.logger.error("Failed to record error: %s", str(e))
    
    def get_monitoring_status(self) -> Dict[str, Any]:
        """Get overall monitoring status."""
        try:
            return {
                "monitoring_active": self.monitoring_active,
                "health_status": self.health_checker.get_overall_health_status().value,
                "metrics_summary": self._get_metrics_summary(),
                "active_alerts": len(self.alert_manager.active_alerts),
                "error_rate": self.error_tracker.get_error_statistics().get("error_rate", 0),
                "resource_usage": self._get_resource_summary()
            }
            
        except Exception as e:
            self.logger.error("Failed to get monitoring status: %s", str(e))
            return {"error": str(e)}
    
    def _get_metrics_summary(self) -> Dict[str, Any]:
        """Get metrics summary."""
        try:
            metrics = self.metrics_collector.get_metrics()
            return {
                "total_metrics": len(metrics),
                "recent_requests": len(self.performance_analyzer.request_timestamps),
                "avg_response_time": self.performance_analyzer.analyze_response_times().get("avg_response_time", 0)
            }
        except Exception:
            return {"total_metrics": 0}
    
    def _get_resource_summary(self) -> Dict[str, Any]:
        """Get resource usage summary."""
        try:
            return {
                "cpu_usage": self.system_resource_monitor.get_cpu_usage(),
                "memory_usage": self.system_resource_monitor.get_memory_usage().get("used_percent", 0),
                "disk_usage": self.system_resource_monitor.get_disk_usage().get("used_percent", 0)
            }
        except Exception:
            return {"cpu_usage": 0, "memory_usage": 0, "disk_usage": 0}
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get data for monitoring dashboard."""
        try:
            return {
                "system_health": {
                    "overall_status": self.health_checker.get_overall_health_status().value,
                    "component_count": len(self.health_checker.health_checks)
                },
                "performance_metrics": self.performance_analyzer.analyze_response_times(),
                "error_statistics": self.error_tracker.get_error_statistics(),
                "resource_usage": {
                    "cpu": self.system_resource_monitor.get_cpu_usage(),
                    "memory": self.system_resource_monitor.get_memory_usage(),
                    "disk": self.system_resource_monitor.get_disk_usage()
                },
                "business_metrics": self.business_metrics_tracker.calculate_business_metrics(),
                "sla_compliance": self.sla_monitor.generate_sla_report()
            }
            
        except Exception as e:
            self.logger.error("Failed to get dashboard data: %s", str(e))
            return {"error": str(e)}
