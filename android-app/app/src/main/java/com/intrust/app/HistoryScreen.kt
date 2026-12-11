
package com.intrust.app

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.intrust.app.data.remote.ApiClient
import com.intrust.app.data.remote.HistoryResponse
import com.intrust.app.data.remote.IntrustApi

@Composable
fun HistoryScreen(
    textColor: Color,
    secondaryText: Color,
    accent: Color,
    surface: Color,
    accessToken: String
) {
    var investigations by remember {
        mutableStateOf(HistoryResponse(0, emptyList()))
    }

    var loading by remember { mutableStateOf(true) }
    var error by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(accessToken) {
        loading = true
        error = null

        try {
            val api = ApiClient.retrofit.create(IntrustApi::class.java)

            val response = api.getInvestigations(
                "Bearer $accessToken"
            )

            if (response.isSuccessful) {
                investigations = response.body()
                    ?: HistoryResponse(0, emptyList())
            } else {
                error = "Unable to load investigation history."
            }
        } catch (e: Exception) {
            error = "Connection error: ${e.message}"
        } finally {
            loading = false
        }
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Color.Transparent)
            .padding(horizontal = 20.dp, vertical = 16.dp)
    ) {
        Text(
            text = "Investigation History",
            color = textColor,
            fontSize = 25.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(modifier = Modifier.height(6.dp))

        Text(
            text = "Review your previous security investigations.",
            color = secondaryText,
            fontSize = 14.sp
        )

        Spacer(modifier = Modifier.height(22.dp))

        Text(
            text = "${investigations.total} Investigations",
            color = accent,
            fontWeight = FontWeight.SemiBold,
            fontSize = 15.sp
        )

        Spacer(modifier = Modifier.height(14.dp))

        when {
            loading -> {
                Box(
                    modifier = Modifier.fillMaxSize(),
                    contentAlignment = Alignment.Center
                ) {
                    CircularProgressIndicator(color = accent)
                }
            }

            error != null -> {
                Box(
                    modifier = Modifier.fillMaxSize(),
                    contentAlignment = Alignment.Center
                ) {
                    Text(
                        text = error ?: "Something went wrong.",
                        color = secondaryText
                    )
                }
            }

            investigations.investigations.isEmpty() -> {
                Box(
                    modifier = Modifier.fillMaxSize(),
                    contentAlignment = Alignment.Center
                ) {
                    Column(
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        Text("No investigations yet", color = textColor,
                            fontSize = 18.sp,
                            fontWeight = FontWeight.SemiBold)

                        Spacer(modifier = Modifier.height(8.dp))

                        Text(
                            "Your completed investigations will appear here.",
                            color = secondaryText,
                            fontSize = 13.sp
                        )
                    }
                }
            }

            else -> {
                LazyColumn(
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                    contentPadding = PaddingValues(bottom = 24.dp)
                ) {
                    items(
                        investigations.investigations,
                        key = { it.investigationId }
                    ) { item ->

                        InvestigationHistoryCard(
                            reference = item.referenceCode ?: item.investigationId,
                            inputType = item.inputType,
                            riskLevel = item.riskLevel ?: "Unknown",
                            riskScore = item.riskScore,
                            status = item.status,
                            date = item.createdAt,
                            summary = item.summary ?: "No summary available.",
                            textColor = textColor,
                            secondaryText = secondaryText,
                            accent = accent,
                            surface = surface
                        )
                    }
                }
            }
        }
    }
}

@Composable
fun InvestigationHistoryCard(
    reference: String,
    inputType: String,
    riskLevel: String,
    riskScore: Int?,
    status: String,
    date: String,
    summary: String,
    textColor: Color,
    secondaryText: Color,
    accent: Color,
    surface: Color
) {
    val riskColor = when (riskLevel.uppercase()) {
        "HIGH", "CRITICAL" -> Color(0xFFE05252)
        "MEDIUM" -> Color(0xFFE6A23C)
        "LOW" -> Color(0xFF2EAA78)
        else -> accent
    }

    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(18.dp),
        colors = CardDefaults.cardColors(
            containerColor = surface
        ),
        elevation = CardDefaults.cardElevation(
            defaultElevation = 2.dp
        )
    ) {
        Column(
            modifier = Modifier.padding(16.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = inputType.uppercase(),
                    color = accent,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold
                )

                Surface(
                    color = riskColor.copy(alpha = 0.13f),
                    shape = RoundedCornerShape(20.dp)
                ) {
                    Text(
                        text = riskLevel.uppercase(),
                        color = riskColor,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier.padding(
                            horizontal = 11.dp,
                            vertical = 6.dp
                        )
                    )
                }
            }

            Spacer(modifier = Modifier.height(12.dp))

            Text(
                text = summary,
                color = textColor,
                fontSize = 15.sp,
                fontWeight = FontWeight.SemiBold
            )

            Spacer(modifier = Modifier.height(12.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "Risk Score: ${riskScore?.toString() ?: "N/A"}",
                    color = riskColor,
                    fontWeight = FontWeight.Bold,
                    fontSize = 13.sp
                )

                Text(
                    text = status.uppercase(),
                    color = secondaryText,
                    fontSize = 11.sp
                )
            }

            Spacer(modifier = Modifier.height(10.dp))

            HorizontalDivider(
                color = secondaryText.copy(alpha = 0.15f)
            )

            Spacer(modifier = Modifier.height(10.dp))

            Text(
                text = "Reference: $reference",
                color = secondaryText,
                fontSize = 11.sp
            )

            Spacer(modifier = Modifier.height(4.dp))

            Text(
                text = date,
                color = secondaryText,
                fontSize = 11.sp
            )
        }
    }
}
