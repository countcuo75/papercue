package com.papercue.data.repo

import com.papercue.data.local.MindmapNodeEntity

object MindmapExporter {
    private val sections = listOf(
        "PROBLEM" to "研究问题",
        "METHOD" to "核心方法",
        "ASSUMPTION_MATH" to "关键假设与公式",
        "EXPERIMENT_LIMIT" to "实验与局限",
    )

    fun toMarkdown(paperTitle: String, nodes: List<MindmapNodeEntity>): String {
        val sb = StringBuilder()
        sb.appendLine("# $paperTitle")
        sb.appendLine()
        val grouped = nodes.groupBy { it.dimension }
        for ((dim, label) in sections) {
            sb.appendLine("## $label")
            grouped[dim].orEmpty().forEach { node ->
                val ref = node.sourcePage?.let { " [p.$it]" } ?: ""
                sb.appendLine("- **${node.title}**$ref: ${node.summary}")
            }
            sb.appendLine()
        }
        return sb.toString().trim() + "
"
    }

    fun toOpml(paperTitle: String, nodes: List<MindmapNodeEntity>): String {
        fun esc(s: String) = s
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace(""", "&quot;")

        val sb = StringBuilder()
        sb.appendLine("<?xml version="1.0" encoding="UTF-8"?>")
        sb.appendLine("<opml version="2.0">")
        sb.appendLine("  <head><title>${esc(paperTitle)}</title></head>")
        sb.appendLine("  <body>")
        sb.appendLine("    <outline text="${esc(paperTitle)}">")
        val grouped = nodes.groupBy { it.dimension }
        for ((dim, label) in sections) {
            sb.appendLine("      <outline text="${esc(label)}">")
            grouped[dim].orEmpty().forEach { node ->
                val ref = node.sourcePage?.let { " [p.$it]" } ?: ""
                sb.appendLine(
                    "        <outline text="${esc(node.title)}" _note="${esc(node.summary + ref)}" />"
                )
            }
            sb.appendLine("      </outline>")
        }
        sb.appendLine("    </outline>")
        sb.appendLine("  </body>")
        sb.appendLine("</opml>")
        return sb.toString()
    }
}
