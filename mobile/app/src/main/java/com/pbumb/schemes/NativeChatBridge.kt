package com.pbumb.schemes

import android.content.Context
import android.webkit.JavascriptInterface
import org.json.JSONObject

class NativeChatBridge(context: Context) {
    private val rag = LocalRag(context)

    @JavascriptInterface
    fun send(payloadJson: String): String {
        return try {
            val obj = JSONObject(payloadJson)
            val query = obj.optString("message")
            rag.answer(query).toString()
        } catch (e: Exception) {
            JSONObject(mapOf(
                "reply" to "Sorry, I could not process your request.",
                "sources" to emptyList<Any>(),
                "followups" to emptyList<String>()
            )).toString()
        }
    }
}

