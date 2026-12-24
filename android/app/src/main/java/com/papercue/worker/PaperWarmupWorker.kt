package com.papercue.worker

import android.content.Context
import androidx.work.Constraints
import androidx.work.CoroutineWorker
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import androidx.work.workDataOf

/**
 * Background PDF indexing & symbol warmup constrained to charging / unmetered Wi-Fi
 * to protect Pixel 10's 4970 mAh battery budget.
 */
class PaperWarmupWorker(
    appContext: Context,
    params: WorkerParameters
) : CoroutineWorker(appContext, params) {

    override suspend fun doWork(): Result {
        val paperId = inputData.getString(KEY_PAPER_ID) ?: return Result.failure()
        // TODO(T1-device): Invoke local PdfRenderer page count & trigger /api/v1/papers/parse when permitted.
        return Result.success(workDataOf(KEY_PAPER_ID to paperId))
    }

    companion object {
        const val KEY_PAPER_ID = "paper_id"

        fun enqueue(context: Context, paperId: String) {
            val constraints = Constraints.Builder()
                .setRequiresCharging(true)
                .setRequiredNetworkType(NetworkType.UNMETERED)
                .build()

            val request = OneTimeWorkRequestBuilder<PaperWarmupWorker>()
                .setConstraints(constraints)
                .setInputData(workDataOf(KEY_PAPER_ID to paperId))
                .build()

            WorkManager.getInstance(context).enqueue(request)
        }
    }
}
