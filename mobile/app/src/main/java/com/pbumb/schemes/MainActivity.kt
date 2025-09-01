package com.pbumb.schemes

import android.annotation.SuppressLint
import android.os.Bundle
import android.webkit.WebChromeClient
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import com.google.android.material.appbar.MaterialToolbar

class MainActivity : AppCompatActivity() {
    private lateinit var webView: WebView

    private val prefs by lazy { getSharedPreferences("app", MODE_PRIVATE) }
    private var serverUrl: String
        // blank means offline mode by default
        get() = prefs.getString("server_url", "") ?: ""
        set(v) { prefs.edit().putString("server_url", v).apply() }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContentView(R.layout.activity_main)

        val toolbar = findViewById<MaterialToolbar>(R.id.toolbar)
        toolbar.setOnMenuItemClickListener {
            when (it.itemId) {
                R.id.action_set_server -> { showSetServerDialog(); true }
                R.id.action_about -> { showAboutPage(); true }
                else -> false
            }
        }

        webView = findViewById(R.id.webview)
        webView.webViewClient = WebViewClient()
        webView.webChromeClient = WebChromeClient()
        with(webView.settings) {
            javaScriptEnabled = true
            domStorageEnabled = true
            cacheMode = WebSettings.LOAD_DEFAULT
            allowContentAccess = false
            allowFileAccess = false
        }

        loadFrontend()
    }

    private fun loadFrontend() {
        val srv = serverUrl.trim()
        if (srv.isEmpty()) {
            // Offline: load bundled assets and add JS bridge
            webView.addJavascriptInterface(NativeChatBridge(this), "NativeChat")
            webView.loadUrl("file:///android_asset/index.html")
        } else {
            val url = if (srv.endsWith("/")) srv else "$srv/"
            webView.loadUrl(url)
        }
    }

    private fun showAboutPage() {
        val srv = serverUrl.trim()
        if (srv.isEmpty()) {
            webView.loadUrl("file:///android_asset/about.html")
        } else {
            // When online, still prefer the local About page for consistency
            webView.loadUrl("file:///android_asset/about.html")
        }
    }

    private fun showSetServerDialog() {
        val input = com.google.android.material.textfield.TextInputEditText(this)
        input.hint = getString(R.string.hint_server_url)
        input.setText(serverUrl)

        val container = com.google.android.material.textfield.TextInputLayout(this)
        container.addView(input)
        container.setPadding(48, 0, 48, 0)

        AlertDialog.Builder(this)
            .setTitle("Set Server URL (leave blank for Offline)")
            .setView(container)
            .setPositiveButton(getString(R.string.set)) { d, _ ->
                val v = input.text?.toString()?.trim().orEmpty()
                // Allow blank (offline), or http/https
                if (v.isEmpty() || v.startsWith("http://") || v.startsWith("https://")) {
                    serverUrl = v
                }
                loadFrontend()
                d.dismiss()
            }
            .setNegativeButton(getString(R.string.cancel)) { d, _ -> d.dismiss() }
            .show()
    }

    override fun onBackPressed() {
        if (this::webView.isInitialized && webView.canGoBack()) {
            webView.goBack()
        } else {
            super.onBackPressed()
        }
    }
}
