
package com.intrust.app

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun ProfileScreen(
    textColor: Color,
    secondaryText: Color,
    accent: Color,
    surface: Color,
    userEmail: String,
    onLogout: () -> Unit
) {
    var showLogoutDialog by remember {
        mutableStateOf(false)
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .padding(20.dp)
    ) {

        Text(
            "My Profile",
            color = textColor,
            fontSize = 26.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(Modifier.height(24.dp))

        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(
                containerColor = surface
            )
        ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(22.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {

                Box(
                    modifier = Modifier
                        .size(82.dp)
                        .background(accent, CircleShape),
                    contentAlignment = Alignment.Center
                ) {
                    Icon(
                        Icons.Default.Person,
                        contentDescription = "Profile",
                        tint = Color.White,
                        modifier = Modifier.size(44.dp)
                    )
                }

                Spacer(Modifier.height(16.dp))

                Text(
                    "INTRUST User",
                    color = textColor,
                    fontSize = 20.sp,
                    fontWeight = FontWeight.Bold
                )

                Spacer(Modifier.height(6.dp))

                Text(
                    userEmail,
                    color = secondaryText,
                    fontSize = 13.sp
                )

                Spacer(Modifier.height(14.dp))

                Surface(
                    color = Color(0xFFE1F5E8),
                    shape = RoundedCornerShape(50.dp)
                ) {
                    Row(
                        modifier = Modifier.padding(
                            horizontal = 14.dp,
                            vertical = 7.dp
                        ),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Icon(
                            Icons.Default.CheckCircle,
                            contentDescription = null,
                            tint = Color(0xFF16834A),
                            modifier = Modifier.size(15.dp)
                        )

                        Spacer(Modifier.width(6.dp))

                        Text(
                            "Authenticated",
                            color = Color(0xFF16834A),
                            fontSize = 12.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                    }
                }
            }
        }

        Spacer(Modifier.height(28.dp))

        Text(
            "ACCOUNT",
            color = secondaryText,
            fontSize = 12.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(Modifier.height(12.dp))

        ProfileInfoCard(
            icon = Icons.Default.Email,
            title = "Email address",
            subtitle = userEmail,
            accent = accent,
            textColor = textColor,
            secondaryText = secondaryText,
            surface = surface
        )

        Spacer(Modifier.height(24.dp))

        Text(
            "ABOUT",
            color = secondaryText,
            fontSize = 12.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(Modifier.height(12.dp))

        ProfileInfoCard(
            icon = Icons.Default.Security,
            title = "About INTRUST",
            subtitle = "Your companion for safer job opportunities",
            accent = accent,
            textColor = textColor,
            secondaryText = secondaryText,
            surface = surface
        )

        Spacer(Modifier.height(12.dp))

        ProfileInfoCard(
            icon = Icons.Default.Info,
            title = "Application version",
            subtitle = "Version 1.0.0",
            accent = accent,
            textColor = textColor,
            secondaryText = secondaryText,
            surface = surface
        )

        Spacer(Modifier.weight(1f))

        Button(
            onClick = { showLogoutDialog = true },
            modifier = Modifier
                .fillMaxWidth()
                .height(54.dp),
            shape = RoundedCornerShape(16.dp),
            colors = ButtonDefaults.buttonColors(
                containerColor = Color(0xFFD94A4A)
            )
        ) {
            Icon(
                Icons.Default.Logout,
                contentDescription = null
            )

            Spacer(Modifier.width(10.dp))

            Text(
                "Logout",
                fontWeight = FontWeight.Bold,
                fontSize = 15.sp
            )
        }

        Spacer(Modifier.height(12.dp))

        Text(
            "INTRUST • Stay informed. Stay protected.",
            modifier = Modifier.fillMaxWidth(),
            color = secondaryText,
            fontSize = 11.sp,
            textAlign = androidx.compose.ui.text.style.TextAlign.Center
        )
    }

    if (showLogoutDialog) {
        AlertDialog(
            onDismissRequest = {
                showLogoutDialog = false
            },
            title = {
                Text("Logout?")
            },
            text = {
                Text("Are you sure you want to log out of INTRUST?")
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        showLogoutDialog = false
                        onLogout()
                    }
                ) {
                    Text(
                        "Logout",
                        color = Color(0xFFD94A4A)
                    )
                }
            },
            dismissButton = {
                TextButton(
                    onClick = {
                        showLogoutDialog = false
                    }
                ) {
                    Text("Cancel")
                }
            }
        )
    }
}

@Composable
private fun ProfileInfoCard(
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    title: String,
    subtitle: String,
    accent: Color,
    textColor: Color,
    secondaryText: Color,
    surface: Color
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(16.dp),
        colors = CardDefaults.cardColors(
            containerColor = surface
        )
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Box(
                modifier = Modifier
                    .size(44.dp)
                    .background(
                        accent.copy(alpha = 0.12f),
                        RoundedCornerShape(13.dp)
                    ),
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    icon,
                    contentDescription = null,
                    tint = accent
                )
            }

            Spacer(Modifier.width(14.dp))

            Column {
                Text(
                    title,
                    color = textColor,
                    fontSize = 14.sp,
                    fontWeight = FontWeight.SemiBold
                )

                Spacer(Modifier.height(4.dp))

                Text(
                    subtitle,
                    color = secondaryText,
                    fontSize = 12.sp
                )
            }
        }
    }
}
