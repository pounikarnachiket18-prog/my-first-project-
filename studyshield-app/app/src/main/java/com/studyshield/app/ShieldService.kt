package com.studyshield.app

import android.accessibilityservice.AccessibilityService
import android.content.Intent
import android.os.SystemClock
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo

/**
 * The blocker. Android tells this service whenever the screen changes in YouTube,
 * Instagram or a browser (the apps listed in res/xml/accessibility_config.xml).
 * It looks for the Shorts player, the Reels player, or a bad web address, and if it
 * finds one it presses Back and shows the motivation screen.
 */
class ShieldService : AccessibilityService() {

    private var lastBlockAt = 0L

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        val pkg = event?.packageName?.toString() ?: return
        if (SystemClock.elapsedRealtime() - lastBlockAt < 1500) return   // just blocked; give Back time to work

        val root = rootInActiveWindow ?: return
        if (root.packageName?.toString() != pkg) return

        val reason: String? = when (pkg) {
            YOUTUBE -> if (Store.shortsActive(this) && isYouTubeShorts(root)) "shorts" else null
            INSTAGRAM -> if (Store.reelsActive(this) && isInstagramReels(root)) "reels" else null
            else -> BROWSER_URL_BARS[pkg]?.let { ids ->
                val url = ids.firstNotNullOfOrNull { id -> firstText(root, "$pkg:id/$id") }
                Blocklist.check(url, Store.shortsActive(this), Store.reelsActive(this))
            }
        }
        if (reason != null) block(reason)
    }

    private fun isYouTubeShorts(root: AccessibilityNodeInfo): Boolean {
        // The Shorts player has its own screen pieces with these names.
        if (YT_SHORTS_IDS.any { visible(root, "$YOUTUBE:id/$it") }) return true
        // Backup check: the "Shorts" tab at the bottom is selected.
        return root.findAccessibilityNodeInfosByText("Shorts").any { it.isSelected }
    }

    private fun isInstagramReels(root: AccessibilityNodeInfo): Boolean {
        if (IG_REELS_IDS.any { visible(root, "$INSTAGRAM:id/$it") }) return true
        return root.findAccessibilityNodeInfosByText("Reels").any { it.isSelected }
    }

    private fun visible(root: AccessibilityNodeInfo, fullId: String): Boolean =
        root.findAccessibilityNodeInfosByViewId(fullId).any { it.isVisibleToUser }

    private fun firstText(root: AccessibilityNodeInfo, fullId: String): String? =
        root.findAccessibilityNodeInfosByViewId(fullId).firstOrNull()?.text?.toString()

    private fun block(reason: String) {
        lastBlockAt = SystemClock.elapsedRealtime()
        Store.addBlock(this)
        performGlobalAction(GLOBAL_ACTION_BACK)
        startActivity(
            Intent(this, BlockedActivity::class.java)
                .putExtra(BlockedActivity.EXTRA_REASON, reason)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP)
        )
    }

    override fun onInterrupt() {}

    companion object {
        const val YOUTUBE = "com.google.android.youtube"
        const val INSTAGRAM = "com.instagram.android"

        private val YT_SHORTS_IDS = listOf(
            "reel_recycler", "reel_player_page_container", "reel_watch_player", "shorts_player_container"
        )
        private val IG_REELS_IDS = listOf(
            "clips_viewer_view_pager", "clips_viewer_container", "root_clips_layout", "clips_video_container"
        )

        // Where each browser shows the web address.
        private val BROWSER_URL_BARS = mapOf(
            "com.android.chrome" to listOf("url_bar", "search_box_text"),
            "com.chrome.beta" to listOf("url_bar", "search_box_text"),
            "com.brave.browser" to listOf("url_bar", "search_box_text"),
            "com.microsoft.emmx" to listOf("url_bar", "search_box_text"),
            "com.kiwibrowser.browser" to listOf("url_bar"),
            "com.vivaldi.browser" to listOf("url_bar"),
            "org.mozilla.firefox" to listOf("mozac_browser_toolbar_url_view", "mozac_browser_toolbar_edit_url_view"),
            "com.sec.android.app.sbrowser" to listOf("location_bar_edit_text", "custom_tab_toolbar_url_bar_text"),
            "com.opera.browser" to listOf("url_field"),
            "com.opera.mini.native" to listOf("url_field"),
            "com.duckduckgo.mobile.android" to listOf("omnibarTextInput"),
            "com.mi.globalbrowser" to listOf("url", "search_hint")
        )
    }
}
