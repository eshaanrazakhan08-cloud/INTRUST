
package com.intrust.app

import android.content.Context
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey

object SessionManager {

    private const val PREF_NAME = "intrust_secure_session"
    private const val TOKEN_KEY = "access_token"
    private const val EMAIL_KEY = "user_email"

    private fun getPreferences(context: Context) =
        EncryptedSharedPreferences.create(
            context,
            PREF_NAME,
            MasterKey.Builder(context)
                .setKeyScheme(MasterKey.KeyScheme.AES256_GCM)
                .build(),
            EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
            EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM
        )

    fun saveSession(context: Context, token: String, email: String) {
        getPreferences(context).edit()
            .putString(TOKEN_KEY, token)
            .putString(EMAIL_KEY, email)
            .apply()
    }

    fun getAccessToken(context: Context): String? {
        return getPreferences(context).getString(TOKEN_KEY, null)
    }

    fun getUserEmail(context: Context): String {
        return getPreferences(context).getString(EMAIL_KEY, "") ?: ""
    }

    fun clearSession(context: Context) {
        getPreferences(context).edit().clear().apply()
    }
}
