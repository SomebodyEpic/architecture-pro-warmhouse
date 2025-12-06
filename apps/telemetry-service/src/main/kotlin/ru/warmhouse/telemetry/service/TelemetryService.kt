package ru.warmhouse.telemetry.service

import com.fasterxml.jackson.databind.ObjectMapper
import org.slf4j.LoggerFactory
import org.springframework.stereotype.Service
import org.springframework.transaction.annotation.Transactional
import ru.warmhouse.telemetry.model.TelemetryData
import ru.warmhouse.telemetry.model.dto.*
import ru.warmhouse.telemetry.repository.TelemetryRepository
import java.time.Instant
import java.util.UUID

@Service
class TelemetryService(
    private val repository: TelemetryRepository,
    private val objectMapper: ObjectMapper
) {
    private val logger = LoggerFactory.getLogger(TelemetryService::class.java)

    @Transactional
    fun createTelemetry(request: CreateTelemetryRequest): TelemetryResponse {
        logger.debug("Creating telemetry data for device: ${request.deviceId}")

        val metadata = request.metadata?.let { objectMapper.writeValueAsString(it) }

        val telemetryData = TelemetryData(
            deviceId = request.deviceId,
            metricType = request.metricType,
            value = request.value,
            unit = request.unit,
            timestamp = request.timestamp ?: Instant.now(),
            metadata = metadata
        )

        val saved = repository.save(telemetryData)
        logger.info("Created telemetry data with id: ${saved.id}")

        return saved.toResponse()
    }

    @Transactional
    fun createTelemetryBatch(requests: List<CreateTelemetryRequest>): Pair<Int, List<String>> {
        var processed = 0
        val errors = mutableListOf<String>()

        requests.forEachIndexed { index, request ->
            try {
                createTelemetry(request)
                processed++
            } catch (e: Exception) {
                errors.add("Index $index: ${e.message}")
                logger.error("Failed to process telemetry at index $index", e)
            }
        }

        return Pair(processed, errors)
    }

    fun getTelemetryData(
        deviceId: UUID,
        metricType: String?,
        from: Instant?,
        to: Instant?,
        limit: Int
    ): TelemetryListResponse {
        val data = when {
            metricType != null && from != null && to != null ->
                repository.findByDeviceIdAndMetricTypeAndTimestampBetweenOrderByTimestampDesc(
                    deviceId, metricType, from, to
                )
            from != null && to != null ->
                repository.findByDeviceIdAndTimestampBetweenOrderByTimestampDesc(deviceId, from, to)
            metricType != null ->
                repository.findByDeviceIdAndMetricTypeOrderByTimestampDesc(deviceId, metricType)
            else ->
                repository.findByDeviceIdOrderByTimestampDesc(deviceId)
        }.take(limit)

        return TelemetryListResponse(
            data = data.map { it.toResponse() },
            meta = MetaInfo(
                count = data.size,
                from = from,
                to = to
            )
        )
    }

    fun getLatestTelemetry(deviceId: UUID): LatestTelemetryResponse {
        val latestData = repository.findLatestByDeviceId(deviceId)

        val metrics = latestData.associate { data ->
            data.metricType to MetricValue(
                value = data.value,
                unit = data.unit,
                timestamp = data.timestamp
            )
        }

        return LatestTelemetryResponse(
            deviceId = deviceId,
            metrics = metrics
        )
    }

    fun getAggregatedData(
        deviceId: UUID,
        metricType: String,
        from: Instant,
        to: Instant,
        aggregation: String
    ): AggregatedDataResponse {
        val aggregatedData = repository.findAggregatedData(deviceId, metricType, from, to)

        val periods = if (aggregatedData.isNotEmpty()) {
            listOf(
                AggregatedPeriod(
                    periodStart = from,
                    periodEnd = to,
                    min = aggregatedData[0].minValue,
                    max = aggregatedData[0].maxValue,
                    avg = aggregatedData[0].avgValue,
                    count = aggregatedData[0].count
                )
            )
        } else {
            emptyList()
        }

        return AggregatedDataResponse(
            deviceId = deviceId,
            metricType = metricType,
            aggregation = aggregation,
            data = periods
        )
    }

    private fun TelemetryData.toResponse() = TelemetryResponse(
        id = id!!,
        deviceId = deviceId,
        metricType = metricType,
        value = value,
        unit = unit,
        timestamp = timestamp,
        metadata = metadata
    )
}

