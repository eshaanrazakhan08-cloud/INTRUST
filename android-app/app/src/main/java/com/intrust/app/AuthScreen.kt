
package com.intrust.app

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.intrust.app.data.remote.ApiClient
import com.intrust.app.data.remote.IntrustApi
import com.intrust.app.data.remote.LoginRequest
import com.intrust.app.data.remote.RegisterRequest
import kotlinx.coroutines.launch

@Composable
fun AuthScreen(
    background: Color,
    surface: Color,
    textColor: Color,
    secondaryText: Color,
    accent: Color,
    onAuthenticated: (String, String) -> Unit
) {
    var isRegister by remember { mutableStateOf(false) }
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var loading by remember { mutableStateOf(false) }
    var message by remember { mutableStateOf("") }

    val scope = rememberCoroutineScope()
    val api = remember {
        ApiClient.retrofit.create(IntrustApi::class.java)
    }
    android.util.Log.d("INTRUST_DEBUG", "API client initialized")

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(28.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Text(
            "INTRUST",
            color = accent,
            fontSize = 32.sp,
            fontWeight = FontWeight.ExtraBold
        )

        Spacer(Modifier.height(8.dp))

        Text(
            if (isRegister) "Create your account"
            else "Welcome back",
            color = textColor,
            fontSize = 23.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(Modifier.height(8.dp))

        Text(
            "Your first step towards safer job opportunities.",
            color = secondaryText,
            fontSize = 13.sp
        )

        Spacer(Modifier.height(28.dp))

        OutlinedTextField(
            value = email,
            onValueChange = {
                email = it
                message = ""
            },
            modifier = Modifier.fillMaxWidth(),
            label = { Text("Email address") },
            singleLine = true,
            shape = RoundedCornerShape(14.dp)
        )

        Spacer(Modifier.height(14.dp))

        OutlinedTextField(
            value = password,
            onValueChange = {
                password = it
                message = ""
            },
            modifier = Modifier.fillMaxWidth(),
            label = { Text("Password") },
            visualTransformation = PasswordVisualTransformation(),
            singleLine = true,
            shape = RoundedCornerShape(14.dp)
        )

        Spacer(Modifier.height(18.dp))

        if (message.isNotBlank()) {
            Text(
                message,
                color = if (message.startsWith("Success")) accent
                else MaterialTheme.colorScheme.error,
                fontSize = 13.sp
            )
            Spacer(Modifier.height(12.dp))
        }

        Button(
            onClick = {
                if (email.isBlank() || password.isBlank()) {
                    message = "Please enter your email and password."
                    return@Button
                }

                if (isRegister && password.length < 8) {
                    message = "Password must contain at least 8 characters."
                    return@Button
                }

                scope.launch {
                    loading = true
                    message = ""

                    try {
                        android.util.Log.d("INTRUST_DEBUG", "Login request starting")
                        val response = if (isRegister) {
                            api.register(RegisterRequest(email.trim(), password))
                        } else {
                            api.login(LoginRequest(email.trim(), password))
                        }

                        if (response.isSuccessful) {
                            val result = response.body()
                            val token = result?.accessToken
                            val userEmail = result?.user?.email ?: email.trim()

                            if (!token.isNullOrBlank()) {
                                onAuthenticated(token, userEmail)
                            } else {
                                message = result?.message
                                    ?: "Account created. Please verify your email, then log in."
                            }
                        } else {
                            message = response.errorBody()?.string()
                                ?: "Authentication failed. Please try again."
                        }
                    } catch (e: Exception) {
                        android.util.Log.e("INTRUST_DEBUG", "LOGIN FAILED", e)

                        message = "Connection error: ${e.message ?: "Unable to reach server"}"
                    } finally {
                        loading = false
                    }
                }
            },
            modifier = Modifier
                .fillMaxWidth()
                .height(52.dp),
            enabled = !loading,
            shape = RoundedCornerShape(14.dp),
            colors = ButtonDefaults.buttonColors(
                containerColor = accent
            )
        ) {
            if (loading) {
                CircularProgressIndicator(
                    modifier = Modifier.size(22.dp),
                    color = Color.White,
                    strokeWidth = 2.dp
                )
            } else {
                Text(
                    if (isRegister) "Create account" else "Login",
                    color = Color.White,
                    fontWeight = FontWeight.Bold
                )
            }
        }

        TextButton(
            onClick = {
                isRegister = !isRegister
                message = ""
            }
        ) {
            Text(
                if (isRegister)
                    "Already have an account? Login"
                else
                    "New to INTRUST? Create an account",
                color = accent
            )
        }
    }
}
