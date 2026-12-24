package com.papercue.ui.formula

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
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.papercue.agent.session.FormulaWalkthroughState

data class FormulaStepUi(
    val stepIndex: Int,
    val hintText: String,
    val derivationLatex: String,
    val explanation: String,
    val casCheckResult: String
)

@Composable
fun FormulaWalkthroughCard(
    equationLabel: String,
    latexRaw: String,
    verifyStatus: String,
    steps: List<FormulaStepUi>,
    modifier: Modifier = Modifier
) {
    var state by remember(steps.size) { mutableStateOf(FormulaWalkthroughState(totalSteps = steps.size)) }
    var confirmRevealAll by remember { mutableStateOf(false) }

    Card(modifier = modifier.fillMaxWidth()) {
        Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(text = "公式 $equationLabel", style = MaterialTheme.typography.titleMedium)
                Text(text = "校验：$verifyStatus", style = MaterialTheme.typography.labelMedium)
            }
            Text(text = latexRaw, style = MaterialTheme.typography.bodyLarge)

            if (state.hintShown && steps.isNotEmpty()) {
                val hintIndex = state.revealedCount.coerceAtMost(steps.lastIndex)
                Text(
                    text = "提示：${steps[hintIndex].hintText}",
                    style = MaterialTheme.typography.bodyMedium
                )
            }

            steps.take(state.revealedCount).forEach { step ->
                Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Text(
                        text = "第 ${step.stepIndex} 步 [${step.casCheckResult}]：${step.derivationLatex}",
                        style = MaterialTheme.typography.bodyMedium
                    )
                    Text(text = step.explanation, style = MaterialTheme.typography.bodySmall)
                }
            }

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = { state = state.showHint() }) {
                    Text("给我提示")
                }
                Button(
                    onClick = { state = state.revealNextStep() },
                    enabled = state.revealedCount < steps.size
                ) {
                    Text("展开下一步")
                }
                if (state.revealedCount < steps.size) {
                    OutlinedButton(onClick = {
                        if (confirmRevealAll) {
                            state = state.revealAllConfirmed()
                            confirmRevealAll = false
                        } else {
                            confirmRevealAll = true
                        }
                    }) {
                        Text(if (confirmRevealAll) "确认全部展开" else "展开全部")
                    }
                }
            }
        }
    }
}
