package com.papercue.data.local

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import kotlinx.coroutines.flow.Flow

@Dao
interface PaperCueDao {
    @Query("SELECT * FROM papers ORDER BY lastOpenedAt DESC")
    fun observePapers(): Flow<List<PaperEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertPaper(paper: PaperEntity)

    @Query("SELECT * FROM symbols WHERE paperId = :paperId ORDER BY definedPage ASC")
    suspend fun getSymbolsForPaper(paperId: String): List<SymbolEntity>

    @Query("SELECT * FROM term_mastery WHERE canonicalKey = :key LIMIT 1")
    suspend fun getTermMastery(key: String): TermMasteryEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertTermMastery(mastery: TermMasteryEntity)

    @Query("SELECT * FROM mindmap_nodes WHERE paperId = :paperId ORDER BY createdAt ASC")
    fun observeMindmapNodes(paperId: String): Flow<List<MindmapNodeEntity>>
}
