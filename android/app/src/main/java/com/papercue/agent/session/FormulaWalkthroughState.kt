package com.papercue.agent.session

/**
 * Anti-spoiler state machine for progressive formula derivation on Pixel 10.
 */
data class FormulaWalkthroughState(
    val totalSteps: Int,
    val hintShown: Boolean = false,
    val revealedCount: Int = 0
) {
    fun showHint(): FormulaWalkthroughState = copy(hintShown = true)

    fun revealNextStep(): FormulaWalkthroughState =
        copy(revealedCount = (revealedCount + 1).coerceAtMost(totalSteps))

    fun revealAllConfirmed(): FormulaWalkthroughState =
        copy(hintShown = true, revealedCount = totalSteps)

    fun reset(): FormulaWalkthroughState = copy(hintShown = false, revealedCount = 0)
}
