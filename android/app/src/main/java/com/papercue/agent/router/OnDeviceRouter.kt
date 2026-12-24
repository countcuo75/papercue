package com.papercue.agent.router

enum class RouteTarget {
    LOCAL_CACHE,
    ON_DEVICE_NANO,
    CLOUD_FORMULA,
    CLOUD_DIAGRAM,
    CLOUD_TERM,
    CLOUD_MINDMAP,
    OFFLINE_QUEUE
}

enum class SelectionIntent {
    FORMULA,
    DIAGRAM,
    TERM,
    NOTE
}

/**
 * Tiered router adhering to Pixel 10 (12 GB RAM / Tensor G5) on-device vs. cloud split.
 */
class OnDeviceRouter {
    fun classifyIntentOffline(selectedText: String): SelectionIntent {
        val trimmed = selectedText.trim()
        return when {
            trimmed.contains("\\") || Regex("[=+\-*/^_].*[0-9a-zA-Z]").containsMatchIn(trimmed) -> SelectionIntent.FORMULA
            trimmed.startsWith("Figure", ignoreCase = true) || trimmed.startsWith("Fig.", ignoreCase = true) -> SelectionIntent.DIAGRAM
            trimmed.split(" ").size <= 4 -> SelectionIntent.TERM
            else -> SelectionIntent.NOTE
        }
    }

    fun route(
        intent: SelectionIntent,
        isOnline: Boolean,
        isCachedLocally: Boolean
    ): RouteTarget {
        if (isCachedLocally) return RouteTarget.LOCAL_CACHE
        if (!isOnline) {
            return if (intent == SelectionIntent.NOTE) RouteTarget.ON_DEVICE_NANO else RouteTarget.OFFLINE_QUEUE
        }
        return when (intent) {
            SelectionIntent.FORMULA -> RouteTarget.CLOUD_FORMULA
            SelectionIntent.DIAGRAM -> RouteTarget.CLOUD_DIAGRAM
            SelectionIntent.TERM -> RouteTarget.CLOUD_TERM
            SelectionIntent.NOTE -> RouteTarget.CLOUD_MINDMAP
        }
    }
}
