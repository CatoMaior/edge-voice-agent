"""
Metrics Collection Package
=========================

Provides a centralized system for collecting, analyzing and reporting
various performance metrics throughout the pipeline.

Modules:
    - base: Base classes and interfaces for metrics collection
    - memory: Memory (RAM) usage tracking
    - timing: Timing measurements for components and conversation turns
    - performance: Performance metrics like RTF, evaluation rate
    - reporting: Standardized reporting utilities
    - report_storage: Standardized storage for metrics reports
"""

from .base import MetricsCollector, StatisticsResult
from .memory import MemoryMetrics
from .timing import TimingMetrics, ConversationTimingTracker
from .performance import RTFMetrics, EvaluationRateMetrics
from .reporting import generate_report, save_report, format_metrics, metrics_to_json
from .report_storage import save_timing_report

__all__ = [
    'MetricsCollector',
    'StatisticsResult',
    'MemoryMetrics',
    'TimingMetrics',
    'ConversationTimingTracker',
    'RTFMetrics',
    'EvaluationRateMetrics',
    'generate_report',
    'save_report',
    'format_metrics',
    'save_timing_report',
    'metrics_to_json'
]
