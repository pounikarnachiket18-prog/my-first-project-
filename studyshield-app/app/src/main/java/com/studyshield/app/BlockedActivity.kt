package com.studyshield.app

import android.app.Activity
import android.content.Intent
import android.os.Bundle
import android.view.View
import android.widget.Button
import android.widget.TextView

/** The motivation screen shown instead of Shorts, Reels or an adult website. */
class BlockedActivity : Activity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_blocked)
        show(intent)
        findViewById<Button>(R.id.btnFocus).setOnClickListener {
            Timer.start(this, "focus"); goHome()
        }
        findViewById<Button>(R.id.btnBack).setOnClickListener { goHome() }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        show(intent)
    }

    private fun show(i: Intent) {
        val reason = i.getStringExtra(EXTRA_REASON) ?: "shorts"
        val (emoji, title, msg) = when (reason) {
            "shorts" -> Triple("📵", "Shorts blocked", "30 seconds becomes 30 minutes. Not today.")
            "reels" -> Triple("📵", "Reels blocked", "The reels will still be there after your exam. This chance won't wait.")
            "adult" -> Triple("🛡️", "Not this. Not now.", "That site is blocked. This urge will pass in a few minutes. Your goal is bigger than it.")
            else -> Triple("🛡️", "Search blocked", "Let's put that energy into something that builds your future.")
        }
        findViewById<TextView>(R.id.emoji).text = emoji
        findViewById<TextView>(R.id.title).text = title
        findViewById<TextView>(R.id.message).text = msg

        val q = Quotes.random()
        findViewById<TextView>(R.id.quote).text = "“${q.first}”"
        findViewById<TextView>(R.id.quoteBy).text = if (q.second.isBlank()) "" else "— ${q.second}"

        val left = Store.daysLeft(this)
        val today = Store.studyMin(this) / 60.0
        findViewById<TextView>(R.id.countdown).text =
            (if (left >= 0) "$left days to ${Store.examName(this)}\n" else "") +
                String.format("Today: %.1f of %d h studied", today, Store.goalHours(this))

        val tips = findViewById<TextView>(R.id.tips)
        if (reason == "adult" || reason == "search") {
            tips.visibility = View.VISIBLE
            tips.text = "Beat the urge in 5 minutes:\n" +
                "• Stand up and leave the room you're in\n" +
                "• Drink a full glass of cold water\n" +
                "• Do 20 push-ups or squats\n" +
                "• Wash your face, then start a 25-minute session\n" +
                "Every time you say no, it gets easier. 💪"
        } else {
            tips.visibility = View.GONE
        }
    }

    // Back should never return to what was blocked.
    @Deprecated("Deprecated in Java")
    override fun onBackPressed() = goHome()

    private fun goHome() {
        startActivity(Intent(this, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP))
        finish()
    }

    companion object { const val EXTRA_REASON = "reason" }
}
