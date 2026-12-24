package com.papercue.agent.router

import com.papercue.data.local.SyncQueueEntity
import java.util.UUID

/**
 * Manages offline request queueing with exponential backoff for Pixel 10 commuting scenarios.
 */
object SyncQueueManager {
    private const val BASE_BACKOFF_MS = 5_000L
    private const val MAX_BACKOFF_MS = 300_000L

    fun enqueue(
        taskType: String,
        payloadJson: String,
        nowMs: Long = System.currentTimeMillis()
    ): SyncQueueEntity {
        return SyncQueueEntity(
            taskId = UUID.randomUUID().toString(),
            taskType = taskType,
            payloadJson = payloadJson,
            status = "QUEUED",
            retryCount = 0,
            nextRetryAt = nowMs
        )
    }

    fun markFailed(item: SyncQueueEntity, nowMs: Long = System.currentTimeMillis()): SyncQueueEntity {
        val nextRetryCount = item.retryCount + 1
        val delay = (BASE_BACKOFF_MS * (1L shl nextRetryCount.coerceAtMost(6))).coerceAtMost(MAX_BACKOFF_MS)
        return item.copy(
            status = "FAILED",
            retryCount = nextRetryCount,
            nextRetryAt = nowMs + delay
        )
    }

    fun isReadyToRun(item: SyncQueueEntity, nowMs: Long = System.currentTimeMillis()): Boolean {
        return (item.status == "QUEUED" || item.status == "FAILED") && item.nextRetryAt <= nowMs
    }
}
