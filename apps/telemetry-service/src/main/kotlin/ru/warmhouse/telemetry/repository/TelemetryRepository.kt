package ru.warmhouse.telemetry.repository

import org.springframework.data.jpa.repository.JpaRepository
import org.springframework.data.jpa.repository.Query
import org.springframework.data.repository.query.Param
import org.springframework.stereotype.Repository
import ru.warmhouse.telemetry.model.TelemetryData
import java.time.Instant
import java.util.UUID

@Repository
interface TelemetryRepository : JpaRepository<TelemetryData, UUID> {

    fun findByDeviceIdOrderByTimestampDesc(deviceId: UUID): List<TelemetryData>

    fun findByDeviceIdAndMetricTypeOrderByTimestampDesc(
        deviceId: UUID,
        metricType: String
    ): List<TelemetryData>

    fun findByDeviceIdAndTimestampBetweenOrderByTimestampDesc(
        deviceId: UUID,
        from: Instant,
        to: Instant
    ): List<TelemetryData>

    fun findByDeviceIdAndMetricTypeAndTimestampBetweenOrderByTimestampDesc(
        deviceId: UUID,
        metricType: String,
        from: Instant,
        to: Instant
    ): List<TelemetryData>

    @Query("""
        SELECT t FROM TelemetryData t 
        WHERE t.deviceId = :deviceId 
        AND t.timestamp = (
            SELECT MAX(t2.timestamp) FROM TelemetryData t2 
            WHERE t2.deviceId = t.deviceId AND t2.metricType = t.metricType
        )
    """)
    fun findLatestByDeviceId(@Param("deviceId") deviceId: UUID): List<TelemetryData>

    @Query("""
        SELECT t.metricType as metricType, 
               MIN(t.value) as minValue, 
               MAX(t.value) as maxValue, 
               AVG(t.value) as avgValue, 
               COUNT(t) as count
        FROM TelemetryData t 
        WHERE t.deviceId = :deviceId 
        AND t.metricType = :metricType 
        AND t.timestamp BETWEEN :from AND :to
        GROUP BY t.metricType
    """)
    fun findAggregatedData(
        @Param("deviceId") deviceId: UUID,
        @Param("metricType") metricType: String,
        @Param("from") from: Instant,
        @Param("to") to: Instant
    ): List<AggregatedDataProjection>
}

interface AggregatedDataProjection {
    val metricType: String
    val minValue: Double
    val maxValue: Double
    val avgValue: Double
    val count: Long
}

