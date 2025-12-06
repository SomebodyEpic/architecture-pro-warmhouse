package ru.warmhouse.telemetry.model

import jakarta.persistence.*
import java.time.Instant
import java.util.UUID

@Entity
@Table(name = "telemetry_data")
data class TelemetryData(
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    val id: UUID? = null,

    @Column(name = "device_id", nullable = false)
    val deviceId: UUID,

    @Column(name = "metric_type", nullable = false, length = 50)
    val metricType: String,

    @Column(nullable = false)
    val value: Double,

    @Column(length = 20)
    val unit: String? = null,

    @Column(nullable = false)
    val timestamp: Instant = Instant.now(),

    @Column(columnDefinition = "TEXT")
    val metadata: String? = null
)

