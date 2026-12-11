
package com.intrust.app
import androidx.compose.foundation.Image
import androidx.compose.ui.res.painterResource
import okhttp3.MediaType
import okhttp3.RequestBody
import okhttp3.MultipartBody
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.getValue
import androidx.compose.runtime.setValue
import com.intrust.app.data.remote.ApiClient
import com.intrust.app.data.remote.InvestigationItem
import kotlinx.coroutines.launch
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import android.net.Uri
import androidx.compose.ui.draw.clip
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.animateContentSize
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.expandHorizontally
import androidx.compose.animation.shrinkHorizontally
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.platform.LocalContext

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            INTRUSTApp()
        }
    }
}

@Composable
fun INTRUSTApp() {

    val darkMode = isSystemInDarkTheme()

    val background = if (darkMode) Color(0xFF171E2C) else Color(0xFFF2F7FF)
    val surface = if (darkMode) Color(0xFF222D40) else Color.White
    val textColor = if (darkMode) Color.White else Color(0xFF17243A)
    val secondaryText = if (darkMode) Color(0xFFB0BDD0) else Color(0xFF718096)
    val accent = if (darkMode) Color(0xFF8EBBFF) else Color(0xFF326AC0)

    MaterialTheme(
        colorScheme = if (darkMode) {
            darkColorScheme(
                primary = accent,
                background = background,
                surface = surface
            )
        } else {
            lightColorScheme(
                primary = accent,
                background = background,
                surface = surface
            )
        }
    ) {

        var selectedTab by remember { mutableStateOf("Home") }
        var selectedInputType by remember { mutableStateOf("Text") }
        val context = LocalContext.current

        var accessToken by remember {
            mutableStateOf(SessionManager.getAccessToken(context))
        }

        var userEmail by remember {
            mutableStateOf(SessionManager.getUserEmail(context))
        }

        if (accessToken == null) {
            AuthScreen(
                background = background,
                surface = surface,
                textColor = textColor,
                secondaryText = secondaryText,
                accent = accent,
                onAuthenticated = { token, email ->
                    SessionManager.saveSession(context, token, email)

                    accessToken = token
                    userEmail = email
                }
            )
        } else {
            Scaffold(
                containerColor = background,

                bottomBar = {
                    FloatingNavigationBar(
                        selectedTab = selectedTab,
                        onTabSelected = { selectedTab = it },
                        accent = accent,
                        surface = surface,
                        secondaryText = secondaryText
                    )
                }

            ) { padding ->

                AnimatedContent(
                    targetState = selectedTab,
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding),

                    transitionSpec = {

                        (fadeIn(
                            animationSpec = tween(250)
                        ) + slideInHorizontally(
                            initialOffsetX = { it / 12 },
                            animationSpec = tween(250)
                        )) togetherWith

                                (fadeOut(
                                    animationSpec = tween(180)
                                ) + slideOutHorizontally(
                                    targetOffsetX = { -it / 12 },
                                    animationSpec = tween(180)
                                ))
                    },

                    label = "PageTransition"

                ) { tab ->

                    when (tab) {

                        "Home" -> HomeScreen(
                            modifier = Modifier.fillMaxSize(),
                            background = background,
                            surface = surface,
                            textColor = textColor,
                            secondaryText = secondaryText,
                            accent = accent,
                            accessToken = accessToken!!,
                            onInvestigate = { type ->
                                selectedInputType = type
                                selectedTab = "Investigate"
                            },
                            onViewAll = {
                                selectedTab = "History"
                            }
                        )

                        "Investigate" -> InvestigateScreen(
                            textColor = textColor,
                            secondaryText = secondaryText,
                            accent = accent,
                            surface = surface,
                            initialInputType = selectedInputType,
                            accessToken = accessToken!!
                        )

                        "History" -> HistoryScreen(
                            textColor = textColor,
                            secondaryText = secondaryText,
                            accent = accent,
                            surface = surface,
                            accessToken = accessToken!!
                        )

                        "Profile" -> ProfileScreen(
                            textColor = textColor,
                            secondaryText = secondaryText,
                            accent = accent,
                            surface = surface,
                            userEmail = userEmail,
                            onLogout = {
                                SessionManager.clearSession(context)

                                accessToken = null
                                userEmail = ""
                                selectedTab = "Home"
                            }
                        )
                    }
                }
            }
        }
    }
}
@Composable
fun HomeScreen(
    modifier: Modifier = Modifier,
    background: Color,
    surface: Color,
    textColor: Color,
    secondaryText: Color,
    accent: Color,
    accessToken: String,
    onInvestigate: (String) -> Unit,
    onViewAll: () -> Unit
) {
    var recentInvestigations by remember {
        mutableStateOf<List<InvestigationItem>>(emptyList())
    }

    var isLoadingHistory by remember {
        mutableStateOf(true)
    }

    var historyError by remember {
        mutableStateOf(false)
    }

    LaunchedEffect(accessToken) {
        isLoadingHistory = true
        historyError = false

        try {
            val api = ApiClient.retrofit
                .create(com.intrust.app.data.remote.IntrustApi::class.java)

            val response = api.getInvestigations("Bearer $accessToken")

            if (response.isSuccessful) {
                recentInvestigations =
                    response.body()?.investigations?.take(3) ?: emptyList()
            } else {
                historyError = true
            }
        } catch (e: Exception) {
            historyError = true
            android.util.Log.e(
                "INTRUST_HOME",
                "Failed to load recent investigations",
                e
            )
        } finally {
            isLoadingHistory = false
        }
    }

    Column(
        modifier = modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 22.dp)
            .padding(top = 28.dp, bottom = 24.dp)
    ) {

        // HEADER

        Row(verticalAlignment = Alignment.CenterVertically) {
            Image(
                painter = painterResource(id = R.drawable.intrust_logo),
                contentDescription = "INTRUST Logo",
                modifier = Modifier.size(46.dp)
            )

            Spacer(modifier = Modifier.width(12.dp))

            Column {
                Text(
                    "INTRUST",
                    color = textColor,
                    fontSize = 20.sp,
                    fontWeight = FontWeight.ExtraBold,
                    letterSpacing = 1.5.sp
                )

                Text(
                    "YOUR DIGITAL TRUST COMPANION",
                    color = secondaryText,
                    fontSize = 9.sp,
                    letterSpacing = 1.sp
                )
            }

            Spacer(modifier = Modifier.weight(1f))

            Box(
                modifier = Modifier
                    .size(42.dp)
                    .background(surface, CircleShape),
                contentAlignment = Alignment.Center
            ) {
                Text("●", color = accent, fontSize = 17.sp)
            }
        }

        Spacer(modifier = Modifier.height(38.dp))

        // WELCOME SECTION

        Text(
            "Stay one step",
            color = textColor,
            fontSize = 31.sp,
            fontWeight = FontWeight.Bold
        )

        Text(
            "ahead.",
            color = accent,
            fontSize = 31.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(modifier = Modifier.height(10.dp))

        Text(
            "Investigate suspicious job offers, links and documents before you trust them.",
            color = secondaryText,
            fontSize = 14.sp,
            lineHeight = 21.sp
        )

        Spacer(modifier = Modifier.height(25.dp))

        // MAIN INVESTIGATION BUTTON

        Surface(
            modifier = Modifier
                .fillMaxWidth()
                .clickable { onInvestigate("Text") },
            shape = RoundedCornerShape(20.dp),
            color = accent
        ) {
            Row(
                modifier = Modifier.padding(20.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        "Start investigation",
                        color = Color.White,
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold
                    )

                    Spacer(modifier = Modifier.height(5.dp))

                    Text(
                        "Check before you trust.",
                        color = Color.White.copy(alpha = 0.85f),
                        fontSize = 12.sp
                    )
                }

                Text("→", color = Color.White, fontSize = 30.sp)
            }
        }

        Spacer(modifier = Modifier.height(30.dp))

        // QUICK ACTIONS

        Text(
            "What would you like to check?",
            color = textColor,
            fontSize = 17.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(modifier = Modifier.height(15.dp))

        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            QuickAction(
                "✎", "Text", surface, textColor,
                Modifier.weight(1f)
            ) {
                onInvestigate("Text")
            }

            QuickAction(
                "↗", "Link", surface, textColor,
                Modifier.weight(1f)
            ) {
                onInvestigate("Link")
            }

            QuickAction(
                "▤", "File", surface, textColor,
                Modifier.weight(1f)
            ) {
                onInvestigate("File")
            }
        }

        Spacer(modifier = Modifier.height(32.dp))

        // RECENT INVESTIGATIONS

        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(
                "Recent investigations",
                color = textColor,
                fontSize = 17.sp,
                fontWeight = FontWeight.Bold
            )

            Spacer(modifier = Modifier.weight(1f))

            Text(
                text = "View all",
                color = accent,
                modifier = Modifier.clickable {
                    onViewAll()
                }
            )
        }

        Spacer(modifier = Modifier.height(15.dp))

        when {
            isLoadingHistory -> {
                Surface(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(18.dp),
                    color = surface
                ) {
                    Column(
                        modifier = Modifier.padding(25.dp),
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        CircularProgressIndicator(
                            modifier = Modifier.size(25.dp),
                            color = accent,
                            strokeWidth = 2.dp
                        )

                        Spacer(modifier = Modifier.height(12.dp))

                        Text(
                            "Loading investigations...",
                            color = secondaryText,
                            fontSize = 13.sp
                        )
                    }
                }
            }

            historyError -> {
                Surface(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(18.dp),
                    color = surface
                ) {
                    Column(
                        modifier = Modifier.padding(22.dp),
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        Text("⚠", fontSize = 28.sp)

                        Spacer(modifier = Modifier.height(8.dp))

                        Text(
                            "Couldn't load investigations",
                            color = textColor,
                            fontWeight = FontWeight.SemiBold
                        )

                        Spacer(modifier = Modifier.height(5.dp))

                        Text(
                            "Please check your connection and try again later.",
                            color = secondaryText,
                            fontSize = 12.sp
                        )
                    }
                }
            }

            recentInvestigations.isEmpty() -> {
                Surface(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(18.dp),
                    color = surface
                ) {
                    Column(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(vertical = 25.dp, horizontal = 18.dp),
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        Text("◷", fontSize = 30.sp, color = accent)

                        Spacer(modifier = Modifier.height(10.dp))

                        Text(
                            "Nothing here yet",
                            color = textColor,
                            fontSize = 15.sp,
                            fontWeight = FontWeight.SemiBold
                        )

                        Spacer(modifier = Modifier.height(5.dp))

                        Text(
                            "Your investigation history will appear here.",
                            color = secondaryText,
                            fontSize = 12.sp
                        )
                    }
                }
            }

            else -> {
                recentInvestigations.forEach { investigation ->
                    RecentInvestigationCard(
                        investigation = investigation,
                        surface = surface,
                        textColor = textColor,
                        secondaryText = secondaryText,
                        accent = accent
                    )

                    Spacer(modifier = Modifier.height(12.dp))
                }
            }
        }

        Spacer(modifier = Modifier.height(20.dp))
    }
}

@Composable
fun RecentInvestigationCard(
    investigation: InvestigationItem,
    surface: Color,
    textColor: Color,
    secondaryText: Color,
    accent: Color
) {
    Surface(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(18.dp),
        color = surface
    ) {
        Column(modifier = Modifier.padding(16.dp)) {

            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    investigation.inputType.uppercase(),
                    color = accent,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold
                )

                Spacer(modifier = Modifier.weight(1f))

                Text(
                    investigation.riskLevel
                        ?.replaceFirstChar { it.uppercase() }
                        ?: "Pending",
                    color = accent,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold
                )
            }

            Spacer(modifier = Modifier.height(10.dp))

            Text(
                investigation.summary?.takeIf { it.isNotBlank() }
                    ?: "Investigation completed.",
                color = textColor,
                fontSize = 14.sp,
                fontWeight = FontWeight.SemiBold,
                maxLines = 2
            )

            Spacer(modifier = Modifier.height(10.dp))

            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    "Risk score: ${investigation.riskScore?.let { "$it/100" } ?: "N/A"}",
                    color = secondaryText,
                    fontSize = 12.sp
                )

                Spacer(modifier = Modifier.weight(1f))

                Text(
                    investigation.referenceCode ?: investigation.status,
                    color = secondaryText,
                    fontSize = 11.sp
                )
            }

            Spacer(modifier = Modifier.height(5.dp))

            Text(
                investigation.createdAt,
                color = secondaryText,
                fontSize = 11.sp
            )
        }
    }
}


@Composable
fun QuickAction(
    symbol: String,
    label: String,
    surface: Color,
    textColor: Color,
    modifier: Modifier = Modifier,
    onClick: () -> Unit
) {

    Surface(
        modifier = modifier.clickable {
            onClick()
        },
        shape = RoundedCornerShape(17.dp),
        color = surface
    ) {

        Column(
            modifier = Modifier.padding(vertical = 18.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {

            Text(
                symbol,
                color = MaterialTheme.colorScheme.primary,
                fontSize = 25.sp
            )

            Spacer(modifier = Modifier.height(8.dp))

            Text(
                label,
                color = textColor,
                fontSize = 13.sp,
                fontWeight = FontWeight.Medium
            )
        }
    }
}

// ANIMATED FLOATING NAVIGATION


@Composable
fun FloatingNavigationBar(
    selectedTab: String,
    onTabSelected: (String) -> Unit,
    accent: Color,
    surface: Color,
    secondaryText: Color
) {

    val tabs = listOf(
        "Home" to "⌂",
        "Investigate" to "⌕",
        "History" to "◷",
        "Profile" to "○"
    )

    Surface(
        modifier = Modifier
            .fillMaxWidth()
            .padding(
                start = 18.dp,
                end = 18.dp,
                bottom = 12.dp
            ),
        shape = RoundedCornerShape(30.dp),
        color = surface,
        shadowElevation = 12.dp
    ) {

        Row(
            modifier = Modifier.padding(
                horizontal = 8.dp,
                vertical = 10.dp
            ),
            horizontalArrangement = Arrangement.SpaceEvenly,
            verticalAlignment = Alignment.CenterVertically
        ) {

            tabs.forEach { (label, symbol) ->

                val selected = selectedTab == label

                val animatedAccent by animateColorAsState(
                    targetValue = if (selected) accent else secondaryText,
                    animationSpec = tween(250),
                    label = "NavigationColor"
                )

                val animatedBackground by animateColorAsState(
                    targetValue = if (selected) {
                        accent.copy(alpha = 0.15f)
                    } else {
                        Color.Transparent
                    },
                    animationSpec = tween(250),
                    label = "NavigationBackground"
                )

                val animatedWeight by animateFloatAsState(
                    targetValue = if (selected) 1.65f else 1f,
                    animationSpec = tween(300),
                    label = "NavigationWidth"
                )

                val pillShape = RoundedCornerShape(22.dp)

                Row(
                    modifier = Modifier
                        .weight(animatedWeight)
                        .animateContentSize(
                            animationSpec = tween(300)
                        )
                        .clip(pillShape)
                        .background(
                            animatedBackground,
                            pillShape
                        )
                        .clickable {
                            onTabSelected(label)
                        }
                        .padding(vertical = 11.dp),

                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically
                ) {

                    Text(
                        symbol,
                        color = animatedAccent,
                        fontSize = 20.sp
                    )

                    AnimatedVisibility(
                        visible = selected,
                        enter = fadeIn(tween(180)) +
                                expandHorizontally(tween(220)),
                        exit = fadeOut(tween(120)) +
                                shrinkHorizontally(tween(180))
                    ) {

                        Row(
                            verticalAlignment = Alignment.CenterVertically
                        ) {

                            Spacer(modifier = Modifier.width(6.dp))

                            Text(
                                label,
                                color = animatedAccent,
                                fontSize = 11.sp,
                                fontWeight = FontWeight.Bold,
                                maxLines = 1
                            )
                        }
                    }
                }
            }
        }
    }
}


// TEMPORARY SCREENS


@Composable
fun SimplePage(
    title: String,
    textColor: Color,
    secondaryText: Color,
    initialInputType: String = "Text"
) {
    if (title == "Investigate") {
        InvestigateScreen(
            textColor = textColor,
            secondaryText = secondaryText,
            accent = MaterialTheme.colorScheme.primary,
            surface = MaterialTheme.colorScheme.surface,
            initialInputType = initialInputType,
            accessToken = ""
        )
    } else {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(24.dp),
            verticalArrangement = Arrangement.Center,
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                title,
                color = textColor,
                fontSize = 28.sp,
                fontWeight = FontWeight.Bold
            )
            Spacer(modifier = Modifier.height(8.dp))
            Text(
                "Your $title screen is coming together.",
                color = secondaryText,
                fontSize = 14.sp
            )
        }
    }
}

@Composable
fun InvestigateScreen(
    textColor: Color,
    secondaryText: Color,
    accent: Color,
    surface: Color,
    initialInputType: String = "Text",
    accessToken: String
) {
    var selectedType by remember(initialInputType) {
        mutableStateOf(initialInputType)
    }
    var inputText by remember { mutableStateOf("") }
    var selectedFileUri by remember { mutableStateOf<Uri?>(null) }
    var isAnalyzing by remember { mutableStateOf(false) }
    var analysisError by remember { mutableStateOf<String?>(null) }
    var analysisResult by remember {
        mutableStateOf<com.intrust.app.data.remote.AnalysisResponse?>(null)
    }

    val scope = rememberCoroutineScope()
    val context = androidx.compose.ui.platform.LocalContext.current

    val api = remember {
        com.intrust.app.data.remote.ApiClient.retrofit
            .create(com.intrust.app.data.remote.IntrustApi::class.java)
    }

    val filePicker = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.OpenDocument()
    ) { uri ->
        selectedFileUri = uri

        if (uri != null) {
            try {
                context.contentResolver.takePersistableUriPermission(
                    uri,
                    android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION
                )
            } catch (e: Exception) {
                android.util.Log.w(
                    "INTRUST_FILE",
                    "Could not persist file permission",
                    e
                )
            }
        }
    }

    val backgroundColor = MaterialTheme.colorScheme.background
    val inputTypes = listOf("Text", "Link", "File")

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 22.dp)
            .padding(top = 28.dp, bottom = 30.dp)
    ) {
        Text(
            "New investigation",
            color = textColor,
            fontSize = 27.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(modifier = Modifier.height(8.dp))

        Text(
            "Check suspicious job offers before you trust them.",
            color = secondaryText,
            fontSize = 14.sp,
            lineHeight = 21.sp
        )

        Spacer(modifier = Modifier.height(28.dp))

        Text(
            "What would you like to check?",
            color = textColor,
            fontSize = 16.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(modifier = Modifier.height(14.dp))

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(9.dp)
        ) {
            inputTypes.forEach { type ->
                val selected = selectedType == type

                Surface(
                    modifier = Modifier
                        .weight(1f)
                        .clickable {
                            selectedType = type
                            inputText = ""
                        },
                    shape = RoundedCornerShape(14.dp),
                    color = if (selected) accent else surface
                ) {
                    Column(
                        modifier = Modifier.padding(vertical = 15.dp),
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        Text(
                            when (type) {
                                "Text" -> "✎"
                                "Link" -> "↗"
                                else -> "▤"
                            },
                            color = if (selected) Color.White else accent,
                            fontSize = 22.sp
                        )

                        Spacer(modifier = Modifier.height(6.dp))

                        Text(
                            type,
                            color = if (selected) Color.White else textColor,
                            fontWeight = FontWeight.SemiBold,
                            fontSize = 13.sp
                        )
                    }
                }
            }
        }

        Spacer(modifier = Modifier.height(24.dp))

        Text(
            when (selectedType) {
                "Text" -> "Paste job offer or message"
                "Link" -> "Enter suspicious website URL"
                else -> "Upload a document"
            },
            color = textColor,
            fontSize = 16.sp,
            fontWeight = FontWeight.Bold
        )

        Spacer(modifier = Modifier.height(12.dp))

        if (selectedType != "File") {
            OutlinedTextField(
                value = inputText,
                onValueChange = { inputText = it },
                modifier = Modifier
                    .fillMaxWidth()
                    .height(190.dp),
                placeholder = {
                    Text(
                        if (selectedType == "Text")
                            "Paste the job offer, recruiter message or company details here..."
                        else
                            "https://example.com/job-offer",
                        color = secondaryText
                    )
                },
                shape = RoundedCornerShape(17.dp),
                colors = OutlinedTextFieldDefaults.colors(
                    focusedBorderColor = accent,
                    unfocusedBorderColor = secondaryText.copy(alpha = 0.35f),
                    focusedTextColor = textColor,
                    unfocusedTextColor = textColor
                )
            )
        } else {
            Surface(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(170.dp)
                    .clickable {
                        filePicker.launch(
                            arrayOf("application/pdf", "image/*")
                        )
                    },
                shape = RoundedCornerShape(17.dp),
                color = surface
            ) {
                Column(
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center
                ) {

                    if (selectedFileUri != null) {
                        val context = androidx.compose.ui.platform.LocalContext.current

                        val fileName = remember(selectedFileUri) {
                            var name = "Selected document"

                            context.contentResolver.query(
                                selectedFileUri!!,
                                null,
                                null,
                                null,
                                null
                            )?.use { cursor ->
                                val nameIndex = cursor.getColumnIndex(
                                    android.provider.OpenableColumns.DISPLAY_NAME
                                )

                                if (cursor.moveToFirst() && nameIndex >= 0) {
                                    name = cursor.getString(nameIndex) ?: name
                                }
                            }

                            name
                        }

                        Text("📄", fontSize = 35.sp)

                        Spacer(modifier = Modifier.height(8.dp))

                        Text(
                            fileName,
                            color = textColor,
                            fontWeight = FontWeight.Bold,
                            fontSize = 14.sp,
                            maxLines = 2
                        )

                        Spacer(modifier = Modifier.height(5.dp))

                        Text(
                            "Document selected ✓",
                            color = accent,
                            fontSize = 12.sp
                        )
                    } else {
                        Text("＋", color = accent, fontSize = 35.sp)

                        Spacer(modifier = Modifier.height(8.dp))

                        Text(
                            "Choose a document",
                            color = textColor,
                            fontWeight = FontWeight.Bold
                        )
                    }

                    Spacer(modifier = Modifier.height(5.dp))
                    Text(
                        "PDF or image files",
                        color = secondaryText,
                        fontSize = 12.sp
                    )
                }
            }
        }

        Spacer(modifier = Modifier.height(22.dp))

        Surface(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(16.dp),
            color = accent
        ) {
            Row(
                modifier = Modifier
                    .clickable {
                        if (isAnalyzing) return@clickable


                        scope.launch {
                            isAnalyzing = true
                            analysisError = null
                            analysisResult = null

                            try {
                                val response = if (selectedType == "File") {

                                    val uri = selectedFileUri
                                        ?: throw IllegalStateException("Please select a file first.")

                                    val cursor = context.contentResolver.query(
                                        uri,
                                        arrayOf(android.provider.OpenableColumns.DISPLAY_NAME),
                                        null,
                                        null,
                                        null
                                    )

                                    val fileName = cursor?.use {
                                        if (it.moveToFirst()) it.getString(0) else null
                                    } ?: "upload"

                                    val mimeType =
                                        context.contentResolver.getType(uri) ?: "application/octet-stream"

                                    val inputType = when {
                                        mimeType == "application/pdf" ||
                                                fileName.endsWith(".pdf", ignoreCase = true) -> "pdf"

                                        mimeType.startsWith("image/") -> "image"

                                        fileName.endsWith(".jpg", true) ||
                                                fileName.endsWith(".jpeg", true) ||
                                                fileName.endsWith(".png", true) -> "image"

                                        else -> throw IllegalArgumentException(
                                            "Please select a PDF or image file."
                                        )
                                    }

                                    val fileBytes = context.contentResolver
                                        .openInputStream(uri)
                                        ?.use { it.readBytes() }
                                        ?: throw IllegalStateException("Unable to read selected file.")

                                    val mediaType = MediaType.parse(mimeType)
                                    val fileBody = RequestBody.create(mediaType, fileBytes)

                                    val filePart = MultipartBody.Part.createFormData(
                                        "file",
                                        fileName,
                                        fileBody
                                    )

                                    api.analyzeFile(
                                        token = "Bearer $accessToken",
                                        inputType = RequestBody.create(
                                            MediaType.parse("text/plain"),
                                            inputType
                                        ),
                                        file = filePart
                                    )

                                } else {

                                    if (inputText.isBlank()) {
                                        throw IllegalArgumentException(
                                            "Please enter some content to analyze."
                                        )
                                    }

                                    val request = com.intrust.app.data.remote.AnalyzeRequest(
                                        inputType = if (selectedType == "Text") "text" else "url",
                                        content = inputText.trim()
                                    )

                                    api.analyzeText(
                                        token = "Bearer $accessToken",
                                        request = request
                                    )
                                }

                                if (response.isSuccessful) {
                                    analysisResult = response.body()

                                    if (analysisResult == null) {
                                        analysisError = "The server returned an empty response."
                                    }
                                } else {
                                    analysisError = response.errorBody()?.string()
                                        ?: "Analysis failed. Please try again."
                                }

                            } catch (e: Exception) {
                                android.util.Log.e("INTRUST_UPLOAD", "Analysis failed", e)
                                analysisError = e.message ?: "Something went wrong."
                            } finally {
                                isAnalyzing = false
                            }
                        }

                    }
                    .padding(18.dp),
                horizontalArrangement = Arrangement.Center,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    "Analyze now  →",
                    color = Color.White,
                    fontSize = 16.sp,
                    fontWeight = FontWeight.Bold
                )
            }
        }

        if (isAnalyzing) {
            Spacer(modifier = Modifier.height(16.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.Center,
                verticalAlignment = Alignment.CenterVertically
            ) {
                CircularProgressIndicator(
                    modifier = Modifier.size(22.dp),
                    color = accent
                )
                Spacer(modifier = Modifier.width(12.dp))
                Text("Analyzing with INTRUST...", color = secondaryText)
            }
        }

        analysisError?.let { error ->
            Spacer(modifier = Modifier.height(14.dp))
            Text(
                error,
                color = MaterialTheme.colorScheme.error,
                fontSize = 13.sp
            )
        }

        analysisResult?.let { result ->
            Spacer(modifier = Modifier.height(20.dp))

            Surface(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(18.dp),
                color = surface
            ) {
                Column(modifier = Modifier.padding(18.dp)) {
                    Text(
                        "Investigation result",
                        color = textColor,
                        fontSize = 19.sp,
                        fontWeight = FontWeight.Bold
                    )

                    Spacer(modifier = Modifier.height(12.dp))

                    Text(
                        "Risk level: ${result.riskLevel}",
                        color = accent,
                        fontSize = 17.sp,
                        fontWeight = FontWeight.Bold
                    )

                    Text(
                        "Risk score: ${result.riskScore?.let { "$it/100" } ?: "Unavailable"}",
                        color = textColor
                    )

                    Spacer(modifier = Modifier.height(10.dp))

                    Text(result.summary, color = secondaryText)

                    Spacer(modifier = Modifier.height(16.dp))

                    Text(
                        "Findings",
                        color = textColor,
                        fontWeight = FontWeight.Bold
                    )

                    result.findings.forEach { finding ->
                        Spacer(modifier = Modifier.height(10.dp))
                        Text(finding.title, color = textColor, fontWeight = FontWeight.SemiBold)
                        Text(finding.description, color = secondaryText, fontSize = 13.sp)
                        Text(
                            "Severity: ${finding.severity}",
                            color = accent,
                            fontSize = 12.sp
                        )
                    }

                    Spacer(modifier = Modifier.height(16.dp))

                    Text(
                        "Recommendations",
                        color = textColor,
                        fontWeight = FontWeight.Bold
                    )

                    result.recommendations.forEach { recommendation ->
                        Text("• $recommendation", color = secondaryText, fontSize = 13.sp)
                    }
                }
            }
        }

        Spacer(modifier = Modifier.height(18.dp))

        Surface(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            color = surface
        ) {
            Row(
                modifier = Modifier.padding(15.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text("🛡", fontSize = 22.sp)
                Spacer(modifier = Modifier.width(12.dp))
                Column {
                    Text(
                        "Your safety matters",
                        color = textColor,
                        fontWeight = FontWeight.SemiBold,
                        fontSize = 13.sp
                    )
                    Text(
                        "Review suspicious offers before sharing personal information.",
                        color = secondaryText,
                        fontSize = 11.sp,
                        lineHeight = 16.sp
                    )
                }
            }
        }
    }
}

