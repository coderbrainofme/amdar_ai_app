package com.pbumb.schemes

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.io.BufferedReader
import java.io.InputStreamReader
import java.util.Locale

class LocalRag(private val context: Context) {
    private val stopwords = setOf(
        "a","an","and","are","as","at","be","by","for","from","has","have","he","her","his","i","in","is","it","its","of","on","or","our","she","that","the","their","them","they","this","to","was","we","were","will","with","you","your","yojana","scheme","govt","government","maharashtra"
        ,
        // Marathi (very small set, can extend later)
        "आहे","आहेत","आणि","मध्ये","किंवा","वरील","साठी","पासून","ते","हा","ही","हे","तो","ती","ते","काय","कसे","कोठे"
    )

    private val schemes: List<JSONObject> by lazy { loadSchemesAndProfile() }

    private fun loadSchemesAndProfile(): List<JSONObject> {
        val list = mutableListOf<JSONObject>()
        // Schemes
        try {
            val txt = context.assets.open("schemes.json").use { input ->
                BufferedReader(InputStreamReader(input)).readText()
            }
            val arr = JSONArray(txt)
            for (i in 0 until arr.length()) list.add(arr.getJSONObject(i))
        } catch (_: Exception) {}
        // Profile as searchable item
        try {
            val ptxt = context.assets.open("profile.json").use { input ->
                BufferedReader(InputStreamReader(input)).readText()
            }
            val p = JSONObject(ptxt)
            val content = buildString {
                append(p.optString("title")); append(" ")
                append(p.optString("constituency")); append(" ")
                append(p.optString("party")); append(" ")
                append(p.optString("tenure")); append(" ")
                append(p.optString("phone")); append(" ")
                append(p.optString("email")); append(" ")
                append(p.optString("website")); append(" ")
                (p.optJSONArray("offices") ?: JSONArray()).let { ja -> for (i in 0 until ja.length()) append(ja.getString(i)).append(' ') }
                (p.optJSONArray("initiatives") ?: JSONArray()).let { ja -> for (i in 0 until ja.length()) append(ja.getString(i)).append(' ') }
            }
            val about = JSONObject()
                .put("id", "about-prashant-bumb")
                .put("title", "About " + p.optString("name", "Amdar"))
                .put("description", content)
                .put("eligibility", "")
                .put("benefits", "")
                .put("documents", "")
                .put("how_to_apply", "")
                .put("category", "About")
                .put("state", "Maharashtra")
                .put("tags", JSONArray(listOf("about", "mla", "profile")))
            list.add(0, about)
        } catch (_: Exception) {}
        return list
    }

    private fun tokenize(text: String): List<String> {
        // Keep Devanagari (\u0900-\u097F) and Latin letters/digits
        val cleaned = text.lowercase(Locale.US).replace(Regex("[^a-z0-9\u0900-\u097F\\s]"), " ")
        return cleaned.split(Regex("\\s+")).filter { it.isNotBlank() && it !in stopwords }
    }

    fun search(query: String, topK: Int = 5): List<JSONObject> {
        val qTokens = tokenize(query)
        if (qTokens.isEmpty()) return schemes.take(topK)

        val scores = schemes.mapIndexed { idx, s ->
            val title = s.optString("title")
            val body = listOf(
                s.optString("description"), s.optString("eligibility"), s.optString("benefits"),
                s.optString("documents"), s.optString("how_to_apply"), s.optJSONArray("tags")?.let { ja ->
                    (0 until ja.length()).joinToString(" ") { ja.getString(it) }
                } ?: ""
            ).joinToString(" ")
            val titleToks = tokenize(title).toSet()
            val bodyToks = tokenize(body).toSet()
            var sc = 0.0
            for (t in qTokens) {
                if (titleToks.contains(t)) sc += 2.0
                if (bodyToks.contains(t)) sc += 1.0
            }
            Pair(idx, sc)
        }
        val ranked = scores.sortedByDescending { it.second }.filter { it.second > 0.0 }.map { it.first }
        val picks = if (ranked.isEmpty()) schemes.take(topK) else ranked.take(topK).map { schemes[it] }
        return picks
    }

    fun suggestFollowups(items: List<JSONObject>): List<String> {
        val base = mutableListOf(
            "Who is eligible?",
            "What documents are needed?",
            "How to apply online?",
            "Where is the nearest office?",
        )
        val cats = items.map { it.optString("category").lowercase(Locale.US) }
        if (cats.any { it.contains("farmer") }) base.add("Is there any seasonal assistance?")
        return base.take(5)
    }

    fun answer(query: String): JSONObject {
        val items = search(query, 5)
        val lines = mutableListOf<String>()
        lines.add("Here are the most relevant schemes I found:")
        items.forEachIndexed { i, s ->
            lines.add("\n${i + 1}. ${s.optString("title")}")
            fun add(label: String, key: String) {
                val v = s.optString(key)
                if (v.isNotEmpty()) lines.add("   $label: $v")
            }
            add("Summary", "description")
            add("Eligibility", "eligibility")
            add("Benefits", "benefits")
            add("Documents", "documents")
            add("How to apply", "how_to_apply")
        }
        lines.add("\nReply is based on available scheme data. For more details, refer to official portals or local office.")

        val sources = JSONArray()
        items.forEach { s ->
            sources.put(JSONObject().put("id", s.optString("id")).put("title", s.optString("title")))
        }

        val resp = JSONObject()
        resp.put("reply", lines.joinToString("\n"))
        resp.put("sources", sources)
        val fups = JSONArray()
        suggestFollowups(items).forEach { fups.put(it) }
        resp.put("followups", fups)
        return resp
    }
}
