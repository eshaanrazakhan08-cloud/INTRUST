
package com.intrust.app.data.remote

import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.POST
import okhttp3.MultipartBody
import okhttp3.RequestBody
import retrofit2.http.Multipart
import retrofit2.http.Part

interface IntrustApi {

    @POST("api/v1/login")
    suspend fun login(
        @Body request: LoginRequest
    ): Response<LoginResponse>

    @POST("api/v1/register")
    suspend fun register(
        @Body request: RegisterRequest
    ): Response<LoginResponse>

    @POST("api/v1/analyze")
    suspend fun analyzeText(
        @Header("Authorization") token: String,
        @Body request: AnalyzeRequest
    ): Response<AnalysisResponse>

    @GET("api/v1/investigations")
    suspend fun getInvestigations(
        @Header("Authorization") token: String
    ): Response<HistoryResponse>

    @Multipart
    @POST("api/v1/analyze")
    suspend fun analyzeFile(
        @Header("Authorization") token: String,
        @Part("input_type") inputType: RequestBody,
        @Part file: MultipartBody.Part
    ): Response<AnalysisResponse>
}
