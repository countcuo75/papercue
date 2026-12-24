package com.papercue.ui.reader

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Slider
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

@Composable
fun PdfReaderScreen(
    title: String,
    pageCount: Int,
    initialPage: Int = 1,
    onAskFormula: (Int) -> Unit = {},
    onAskTerm: (Int) -> Unit = {},
    onOpenMindmap: () -> Unit = {}
) {
    var currentPage by remember { mutableIntStateOf(initialPage.coerceIn(1, maxOf(1, pageCount))) }

    Surface(modifier = Modifier.fillMaxSize()) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(16.dp),
            verticalArrangement = Arrangement.SpaceBetween
        ) {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(text = title, style = MaterialTheme.typography.titleLarge)
                Text(
                    text = "第 $currentPage / ${maxOf(1, pageCount)} 页",
                    style = MaterialTheme.typography.bodyMedium
                )
            }

            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                if (pageCount > 1) {
                    Slider(
                        value = currentPage.toFloat(),
                        onValueChange = { currentPage = it.toInt() },
                        valueRange = 1f..pageCount.toFloat(),
                        modifier = Modifier.fillMaxWidth()
                    )
                }
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    Button(
                        onClick = { onAskFormula(currentPage) },
                        modifier = Modifier.weight(1f)
                    ) {
                        Text("公式推演")
                    }
                    Button(
                        onClick = { onAskTerm(currentPage) },
                        modifier = Modifier.weight(1f)
                    ) {
                        Text("术语背景")
                    }
                    Button(
                        onClick = onOpenMindmap,
                        modifier = Modifier.weight(1f)
                    ) {
                        Text("导图")
                    }
                }
            }
        }
    }
}
