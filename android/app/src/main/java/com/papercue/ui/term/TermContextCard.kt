package com.papercue.ui.term

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

@Composable
fun TermContextCard(
    displayName: String,
    intuitionText: String,
    standardDef: String,
    paperContextDef: String,
    mastered: Boolean,
    onToggleMastered: () -> Unit = {},
    modifier: Modifier = Modifier
) {
    var expanded by remember(mastered) { mutableStateOf(!mastered) }

    Card(modifier = modifier.fillMaxWidth()) {
        Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = if (mastered) "$displayName（已掌握）" else displayName,
                    style = MaterialTheme.typography.titleMedium
                )
                TextButton(onClick = { expanded = !expanded }) {
                    Text(if (expanded) "收起" else "展开")
                }
            }

            if (expanded) {
                Text(text = "直觉类比：$intuitionText", style = MaterialTheme.typography.bodyMedium)
                Text(text = "标准定义：$standardDef", style = MaterialTheme.typography.bodySmall)
                Text(text = "本文语境：$paperContextDef", style = MaterialTheme.typography.bodySmall)
                TextButton(onClick = onToggleMastered) {
                    Text(if (mastered) "取消掌握标记" else "标记为已掌握")
                }
            }
        }
    }
}
