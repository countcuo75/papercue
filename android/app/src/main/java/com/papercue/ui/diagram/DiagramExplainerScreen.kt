package com.papercue.ui.diagram

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

data class DiagramRegionUi(
    val stepOrder: Int,
    val label: String,
    val roleSummary: String,
    val ioSpec: String?
)

@Composable
fun DiagramExplainerScreen(
    figureLabel: String,
    overview: String,
    regions: List<DiagramRegionUi>,
    modifier: Modifier = Modifier
) {
    var activeIndex by remember { mutableIntStateOf(0) }
    val active = regions.getOrNull(activeIndex)

    Card(modifier = modifier.fillMaxWidth()) {
        Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Text(text = figureLabel, style = MaterialTheme.typography.titleMedium)
            Text(text = overview, style = MaterialTheme.typography.bodyMedium)

            if (active != null) {
                Text(
                    text = "高亮模块 ${active.stepOrder}/${regions.size}：${active.label}",
                    style = MaterialTheme.typography.labelLarge
                )
                Text(text = active.roleSummary, style = MaterialTheme.typography.bodyMedium)
                active.ioSpec?.let {
                    Text(text = it, style = MaterialTheme.typography.bodySmall)
                }
            }

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(
                    onClick = { if (activeIndex > 0) activeIndex-- },
                    enabled = activeIndex > 0
                ) {
                    Text("上一步")
                }
                Button(
                    onClick = { if (activeIndex < regions.lastIndex) activeIndex++ },
                    enabled = activeIndex < regions.lastIndex
                ) {
                    Text("下一步高亮")
                }
            }
        }
    }
}
