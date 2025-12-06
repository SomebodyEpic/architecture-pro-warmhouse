package ru.warmhouse.telemetry.model.dto

import jakarta.validation.constraints.NotBlank
import jakarta.validation.constraints.NotNull
import java.time.Instant
import java.util.UUID

data class CreateTelemetryRequest(
    @field:NotNull(message = "Device ID is required")
    val deviceId: UUID,

    @field:NotBlank(message = "Metric type is required")
    val metricType: String,

    @field:NotNull(message = "Value is required")
    val value: Double,

    val unit: String? = null,
    val timestamp: Instant? = null,
    val metadata: Map<String, Any>? = null
)

data class TelemetryResponse(
    val id: UUID,
    val deviceId: UUID,
    val metricType: String,
    val value: Double,
    val unit: String?,
    val timestamp: Instant,
    val metadata: String?
)

data class TelemetryListResponse(
    val data: List<TelemetryResponse>,
    val meta: MetaInfo
)

data class MetaInfo(
    val count: Int,
    val from: Instant?,
    val to: Instant?
)

data class LatestTelemetryResponse(
    val deviceId: UUID,
    val metrics: Map<String, MetricValue>
)

data class MetricValue(
    val value: Double,
    val unit: String?,
    val timestamp: Instant
)

data class AggregatedDataResponse(
    val deviceId: UUID,
    val metricType: String,
    val aggregation: String,
    val data: List<AggregatedPeriod>
)

data class AggregatedPeriod(
    val periodStart: Instant,
    val periodEnd: Instant,
    val min: Double,
    val max: Double,
    val avg: Double,
    val count: Long
)

