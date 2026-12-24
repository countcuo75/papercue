package com.papercue.data.local

import androidx.room.Entity
import androidx.room.ForeignKey
import androidx.room.PrimaryKey

@Entity(tableName = "papers")
data class PaperEntity(
    @PrimaryKey val paperId: String,
    val title: String,
    val authorsJson: String,
    val sourceType: String,
    val sourceRef: String,
    val pageCount: Int,
    val parseStatus: String,
    val localFilePath: String,
    val sha256: String,
    val createdAt: Long,
    val lastOpenedAt: Long
)

@Entity(
    tableName = "symbols",
    foreignKeys = [ForeignKey(
        entity = PaperEntity::class,
        parentColumns = ["paperId"],
        childColumns = ["paperId"],
        onDelete = ForeignKey.CASCADE
    )]
)
data class SymbolEntity(
    @PrimaryKey val symbolId: String,
    val paperId: String,
    val latexSymbol: String,
    val plainName: String,
    val meaning: String,
    val shapeOrUnit: String?,
    val definedPage: Int,
    val bboxJson: String?
)

@Entity(tableName = "formulas")
data class FormulaEntity(
    @PrimaryKey val formulaId: String,
    val paperId: String,
    val page: Int,
    val bboxJson: String,
    val latexRaw: String,
    val latexNormalized: String,
    val equationLabel: String?,
    val difficultyLevel: Int,
    val verifyStatus: String
)

@Entity(tableName = "formula_steps")
data class FormulaStepEntity(
    @PrimaryKey val stepId: String,
    val formulaId: String,
    val stepIndex: Int,
    val hintText: String,
    val derivationLatex: String,
    val explanation: String,
    val assumptionsJson: String?,
    val casCheckResult: String,
    val casNote: String?,
    val revealedByUser: Boolean
)

@Entity(tableName = "diagrams")
data class DiagramEntity(
    @PrimaryKey val diagramId: String,
    val paperId: String,
    val page: Int,
    val figureLabel: String,
    val captionText: String,
    val imagePath: String,
    val bboxJson: String
)

@Entity(tableName = "diagram_regions")
data class DiagramRegionEntity(
    @PrimaryKey val regionId: String,
    val diagramId: String,
    val stepOrder: Int,
    val label: String,
    val normBboxJson: String,
    val roleSummary: String,
    val ioSpec: String?,
    val linkedPagesJson: String
)

@Entity(tableName = "terms")
data class TermEntity(
    @PrimaryKey val termId: String,
    val canonicalKey: String,
    val displayName: String,
    val intuitionText: String,
    val standardDef: String,
    val paperContextDef: String,
    val paperId: String?,
    val sourcePage: Int?,
    val prereqTagsJson: String
)

@Entity(tableName = "term_mastery")
data class TermMasteryEntity(
    @PrimaryKey val canonicalKey: String,
    val level: String,
    val encounterCount: Int,
    val updatedAt: Long
)

@Entity(tableName = "mindmap_nodes")
data class MindmapNodeEntity(
    @PrimaryKey val nodeId: String,
    val paperId: String?,
    val parentNodeId: String?,
    val dimension: String,
    val title: String,
    val summary: String,
    val anchorType: String?,
    val anchorRefId: String?,
    val sourcePage: Int?,
    val createdAt: Long,
    val updatedAt: Long
)

@Entity(tableName = "mindmap_edges")
data class MindmapEdgeEntity(
    @PrimaryKey val edgeId: String,
    val fromNodeId: String,
    val toNodeId: String,
    val relationType: String,
    val rationale: String?,
    val isCrossPaper: Boolean
)

@Entity(tableName = "sync_queue")
data class SyncQueueEntity(
    @PrimaryKey val taskId: String,
    val taskType: String,
    val payloadJson: String,
    val status: String,
    val retryCount: Int,
    val nextRetryAt: Long
)
