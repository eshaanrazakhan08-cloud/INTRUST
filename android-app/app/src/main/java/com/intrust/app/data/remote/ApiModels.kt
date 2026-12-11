
package com.intrust.app.data.remote

import com.google.gson.annotations.SerializedName

// Authentication

data class LoginRequest(
    val email: String,
    val password: String
)

data class RegisterRequest(
    val email: String,
    val password: String
)

data class LoginResponse(
    @SerializedName("access_token")
    val accessToken: String? = null,

    @SerializedName("token_type")
    val tokenType: String? = null,

    @SerializedName("expires_in")
    val expiresIn: Int? = null,

    @SerializedName("email_confirmation_required")
    val emailConfirmationRequired: Boolean? = null,

    val message: String? = null,
    val user: AuthUser? = null
)

data class AuthUser(
    val id: String,
    val email: String
)

// Analysis request

data class AnalyzeRequest(
    @SerializedName("input_type")
    val inputType: String,

    val content: String,

    @SerializedName("source_platform")
    val sourcePlatform: String? = null
)

// Analysis response

data class AnalysisResponse(
    @SerializedName("investigation_id")
    val investigationId: String,

    val status: String,

    @SerializedName("risk_score")
    val riskScore: Int?,

    @SerializedName("risk_level")
    val riskLevel: String,

    val summary: String,
    val explanation: String,
    val findings: List<AnalysisFinding>,
    val recommendations: List<String>,
    val limitations: List<String>
)

data class AnalysisFinding(
    @SerializedName("finding_id")
    val findingId: String,

    val title: String,
    val category: String,
    val severity: String,
    val description: String,
    val confidence: Double,
    val evidence: Evidence,

    val source: FindingSource,

    @SerializedName("score_impact")
    val scoreImpact: Int
)

data class Evidence(
    val type: String,
    val value: String,
    val location: String?
)

data class FindingSource(
    val module: String,
    val reference: String?
)

// Investigation history

data class HistoryResponse(
    val total: Int,
    val investigations: List<InvestigationItem>
)

data class InvestigationItem(
    @SerializedName("investigation_id")
    val investigationId: String,

    @SerializedName("reference_code")
    val referenceCode: String?,

    @SerializedName("input_type")
    val inputType: String,

    @SerializedName("source_platform")
    val sourcePlatform: String?,

    val status: String,

    @SerializedName("risk_score")
    val riskScore: Int?,

    @SerializedName("risk_level")
    val riskLevel: String?,

    val summary: String?,

    @SerializedName("evidence_filename")
    val evidenceFilename: String?,

    @SerializedName("created_at")
    val createdAt: String
)
