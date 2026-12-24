package com.papercue.data.repo

import com.papercue.data.local.PaperCueDao
import com.papercue.data.local.PaperEntity
import com.papercue.data.local.SymbolEntity
import kotlinx.coroutines.flow.Flow
import java.security.MessageDigest

class PaperRepository(
    private val dao: PaperCueDao
) {
    fun observeLibrary(): Flow<List<PaperEntity>> = dao.observePapers()

    suspend fun savePaper(paper: PaperEntity) {
        dao.upsertPaper(paper)
    }

    suspend fun getSymbols(paperId: String): List<SymbolEntity> =
        dao.getSymbolsForPaper(paperId)

    fun computeSha256(bytes: ByteArray): String {
        val digest = MessageDigest.getInstance("SHA-256").digest(bytes)
        return digest.joinToString("") { "%02x".format(it) }
    }
}
