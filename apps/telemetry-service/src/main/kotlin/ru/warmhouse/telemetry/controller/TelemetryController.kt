package ru.warmhouse.telemetry.controller

import jakarta.validation.Valid
import org.springframework.http.HttpStatus
import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.*
import ru.warmhouse.telemetry.model.dto.*
import ru.warmhouse.telemetry.service.TelemetryService
import java.time.Instant
import java.util.UUID

@RestController
@RequestMapping("/api/v1/telemetry")
class TelemetryController(
    private val telemetryService: TelemetryService
) {

    @GetMapping
    fun getTelemetryData(
        @RequestParam("device_id") deviceId: UUID,
        @RequestParam("metric_type", required = false) metricType: String?,
        @RequestParam("from", required = false) from: Instant?,
        @RequestParam("to", required = false) to: Instant?,
        @RequestParam("limit", defaultValue = "100") limit: Int
    ): ResponseEntity<TelemetryListResponse> {
        val response = telemetryService.getTelemetryData(
            deviceId = deviceId,
            metricType = metricType,
            from = from,
            to = to,
            limit = minOf(limit, 1000)
        )
        return ResponseEntity.ok(response)
    }

    @PostMapping
    fun createTelemetry(
        @Valid @RequestBody request: CreateTelemetryRequest
    ): ResponseEntity<TelemetryResponse> {
        val response = telemetryService.createTelemetry(request)
        return ResponseEntity.status(HttpStatus.CREATED).body(response)
    }

    @PostMapping("/batch")
    fun createTelemetryBatch(
        @Valid @RequestBody request: BatchTelemetryRequest
    ): ResponseEntity<BatchResponse> {
        val (processed, errors) = telemetryService.createTelemetryBatch(request.items)
        return ResponseEntity.status(HttpStatus.CREATED).body(
            BatchResponse(
                processed = processed,
                failed = errors.size,
                errors = errors.mapIndexed { index, error ->
                    BatchError(index = index, error = error)
                }
            )
        )
    }

    @GetMapping("/devices/{deviceId}/latest")
    fun getLatestTelemetry(
        @PathVariable deviceId: UUID
    ): ResponseEntity<LatestTelemetryResponse> {
        val response = telemetryService.getLatestTelemetry(deviceId)
        return ResponseEntity.ok(response)
    }

    @GetMapping("/aggregates")
    fun getAggregatedData(
        @RequestParam("device_id") deviceId: UUID,
        @RequestParam("metric_type") metricType: String,
        @RequestParam("aggregation") aggregation: String,
        @RequestParam("from") from: Instant,
        @RequestParam("to") to: Instant
    ): ResponseEntity<AggregatedDataResponse> {
        val response = telemetryService.getAggregatedData(
            deviceId = deviceId,
            metricType = metricType,
            from = from,
            to = to,
            aggregation = aggregation
        )
        return ResponseEntity.ok(response)
    }
}

data class BatchTelemetryRequest(
    val items: List<CreateTelemetryRequest>
)

data class BatchResponse(
    val processed: Int,
    val failed: Int,
    val errors: List<BatchError>
)

data class BatchError(
    val index: Int,
    val error: String
)

