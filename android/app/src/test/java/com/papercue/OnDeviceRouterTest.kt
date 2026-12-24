package com.papercue

import com.papercue.agent.router.OnDeviceRouter
import com.papercue.agent.router.RouteTarget
import com.papercue.agent.router.SelectionIntent
import com.papercue.agent.session.FormulaWalkthroughState
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class OnDeviceRouterTest {
    private val router = OnDeviceRouter()

    @Test
    fun testIntentAndRoutingMatrix() {
        assertEquals(SelectionIntent.FORMULA, router.classifyIntentOffline("y = x^2 + 1"))
        assertEquals(SelectionIntent.DIAGRAM, router.classifyIntentOffline("Figure 2 shows overview"))
        assertEquals(SelectionIntent.TERM, router.classifyIntentOffline("Self Attention"))

        assertEquals(RouteTarget.LOCAL_CACHE, router.route(SelectionIntent.FORMULA, isOnline = false, isCachedLocally = true))
        assertEquals(RouteTarget.OFFLINE_QUEUE, router.route(SelectionIntent.FORMULA, isOnline = false, isCachedLocally = false))
        assertEquals(RouteTarget.ON_DEVICE_NANO, router.route(SelectionIntent.NOTE, isOnline = false, isCachedLocally = false))
        assertEquals(RouteTarget.CLOUD_FORMULA, router.route(SelectionIntent.FORMULA, isOnline = true, isCachedLocally = false))
    }

    @Test
    fun testFormulaWalkthroughAntiSpoilerState() {
        val initial = FormulaWalkthroughState(totalSteps = 3)
        assertFalse(initial.hintShown)
        assertEquals(0, initial.revealedCount)

        val hinted = initial.showHint()
        assertTrue(hinted.hintShown)
        assertEquals(0, hinted.revealedCount)

        val step1 = hinted.revealNextStep()
        assertEquals(1, step1.revealedCount)

        val all = step1.revealAllConfirmed()
        assertEquals(3, all.revealedCount)

        val reset = all.reset()
        assertFalse(reset.hintShown)
        assertEquals(0, reset.revealedCount)
    }
}
