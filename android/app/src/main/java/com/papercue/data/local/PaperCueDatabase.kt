package com.papercue.data.local

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase

@Database(
    entities = [
        PaperEntity::class,
        SymbolEntity::class,
        FormulaEntity::class,
        FormulaStepEntity::class,
        DiagramEntity::class,
        DiagramRegionEntity::class,
        TermEntity::class,
        TermMasteryEntity::class,
        MindmapNodeEntity::class,
        MindmapEdgeEntity::class,
        SyncQueueEntity::class,
    ],
    version = 1,
    exportSchema = true,
)
abstract class PaperCueDatabase : RoomDatabase() {
    abstract fun paperCueDao(): PaperCueDao

    companion object {
        @Volatile
        private var INSTANCE: PaperCueDatabase? = null

        fun getInstance(context: Context): PaperCueDatabase {
            return INSTANCE ?: synchronized(this) {
                INSTANCE ?: Room.databaseBuilder(
                    context.applicationContext,
                    PaperCueDatabase::class.java,
                    "papercue_encrypted.db"
                )
                    // Production builds must attach SQLCipher SupportFactory using a Titan M2 / Keystore key.
                    .fallbackToDestructiveMigration()
                    .build()
                    .also { INSTANCE = it }
            }
        }
    }
}
