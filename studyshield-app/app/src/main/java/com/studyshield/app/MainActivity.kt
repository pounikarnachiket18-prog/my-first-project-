package com.studyshield.app

import android.Manifest
import android.app.Activity
import android.content.ClipData
import android.content.ClipboardManager
import android.content.ComponentName
import android.content.Intent
import android.graphics.Paint
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.view.Gravity
import android.view.inputmethod.EditorInfo
import android.widget.Button
import android.widget.CheckBox
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.TextView
import android.widget.Toast
import org.json.JSONArray
import org.json.JSONObject
import java.util.Calendar
import java.util.Locale

/** The dashboard you see when you open the app. */
class MainActivity : Activity() {

    private val handler = Handler(Looper.getMainLooper())
    private val tick = object : Runnable {
        override fun run() { updateTimer(); handler.postDelayed(this, 1000) }
    }

    private lateinit var clock: TextView
    private lateinit var timerLabel: TextView
    private lateinit var timerProgress: ProgressBar
    private lateinit var btnStart: Button
    private lateinit var btnStop: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        clock = findViewById(R.id.clock)
        timerLabel = findViewById(R.id.timerLabel)
        timerProgress = findViewById(R.id.timerProgress)
        btnStart = findViewById(R.id.btnStart)
        btnStop = findViewById(R.id.btnStop)

        findViewById<Button>(R.id.btnSettings).setOnClickListener {
            startActivity(Intent(this, SettingsActivity::class.java))
        }
        findViewById<Button>(R.id.btnProtect).setOnClickListener {
            startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
            Toast.makeText(this, "Find StudyShield in the list and turn it on", Toast.LENGTH_LONG).show()
        }
        findViewById<Button>(R.id.btnQuote).setOnClickListener { showQuote() }
        btnStart.setOnClickListener {
            Timer.start(this, "focus")
            updateTimer()
        }
        btnStop.setOnClickListener { Timer.stop(this); updateTimer(); refreshToday() }

        val input = findViewById<EditText>(R.id.taskInput)
        val add = { addTask(input.text.toString()); input.setText("") }
        findViewById<Button>(R.id.btnAddTask).setOnClickListener { add() }
        input.setOnEditorActionListener { _, action, _ ->
            if (action == EditorInfo.IME_ACTION_DONE) { add(); true } else false
        }

        findViewById<Button>(R.id.btnCopyDns).setOnClickListener {
            getSystemService(ClipboardManager::class.java)
                .setPrimaryClip(ClipData.newPlainText("Private DNS", "family.cloudflare-dns.com"))
            Toast.makeText(this, "Copied. Now paste it in Private DNS.", Toast.LENGTH_SHORT).show()
        }
        findViewById<Button>(R.id.btnOpenDns).setOnClickListener {
            startActivity(Intent(Settings.ACTION_WIRELESS_SETTINGS))
        }

        // Android 13+ asks before an app may show notifications.
        if (Build.VERSION.SDK_INT >= 33 &&
            checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED
        ) {
            requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 1)
        }
        Notifs.scheduleHourly(this)
        showQuote()
    }

    override fun onResume() {
        super.onResume()
        refreshHeader()
        refreshProtection()
        refreshToday()
        refreshTasks()
        handler.post(tick)
    }

    override fun onPause() {
        super.onPause()
        handler.removeCallbacks(tick)
    }

    // ---------- Header ----------
    private fun refreshHeader() {
        val h = Calendar.getInstance().get(Calendar.HOUR_OF_DAY)
        val hello = when { h < 12 -> "Good morning"; h < 17 -> "Good afternoon"; else -> "Good evening" }
        val name = Store.name(this)
        findViewById<TextView>(R.id.greeting).text = if (name.isBlank()) "$hello 👋" else "$hello, $name 👋"
        val left = Store.daysLeft(this)
        findViewById<TextView>(R.id.daysLeft).text = if (left >= 0) left.toString() else "🎉"
        findViewById<TextView>(R.id.daysLabel).text = when {
            left > 1 -> "days to ${Store.examName(this)}"
            left == 1 -> "day to ${Store.examName(this)}. You've got this!"
            left == 0 -> "${Store.examName(this)} is today. All the best!"
            else -> "Exam done. Set your next goal in Settings."
        }
    }

    private fun showQuote() {
        val q = Quotes.random()
        findViewById<TextView>(R.id.quote).text = "“${q.first}”"
        findViewById<TextView>(R.id.quoteBy).text = if (q.second.isBlank()) "" else "— ${q.second}"
    }

    // ---------- Is the blocker switched on? ----------
    private fun refreshProtection() {
        val me = ComponentName(this, ShieldService::class.java).flattenToString()
        val enabled = (Settings.Secure.getString(contentResolver, Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES) ?: "")
            .split(':').any { it.equals(me, ignoreCase = true) }
        val status = findViewById<TextView>(R.id.protectStatus)
        val help = findViewById<TextView>(R.id.protectHelp)
        val btn = findViewById<Button>(R.id.btnProtect)
        if (enabled) {
            status.text = "ON 🛡️  Shorts, Reels and adult sites are blocked"
            status.setTextColor(getColor(R.color.good))
            help.text = "Blocked today: ${Store.blocks(this)}"
            btn.visibility = android.view.View.GONE
        } else {
            status.text = "OFF ⚠️  Nothing is being blocked"
            status.setTextColor(getColor(R.color.bad))
            help.text = "Tap the button, open “Installed apps” or “Downloaded apps”, choose StudyShield and switch it on. " +
                "If Android says it's a restricted setting: open App info for StudyShield, tap ⋮ (top right) → Allow restricted settings, then try again."
            btn.visibility = android.view.View.VISIBLE
        }
    }

    // ---------- Timer ----------
    private fun updateTimer() {
        val mode = Store.timerMode(this)
        if (mode == null) {
            clock.text = String.format(Locale.US, "%02d:00", Store.focusMin(this))
            timerLabel.text = "Focus timer"
            timerProgress.progress = 0
            btnStart.visibility = android.view.View.VISIBLE
            btnStop.visibility = android.view.View.GONE
            return
        }
        val total = Store.timerMinutes(this) * 60_000L
        val left = (Store.timerEnd(this) - System.currentTimeMillis()).coerceAtLeast(0)
        val sec = (left + 999) / 1000
        clock.text = String.format(Locale.US, "%02d:%02d", sec / 60, sec % 60)
        timerLabel.text = if (mode == "focus") "Focusing… stay off your phone" else "Break: stretch, water, breathe"
        timerProgress.progress = if (total > 0) ((total - left) * 1000 / total).toInt() else 0
        btnStart.visibility = android.view.View.GONE
        btnStop.visibility = android.view.View.VISIBLE
        btnStop.text = if (mode == "focus") "Stop" else "Skip break"
        if (left == 0L) refreshToday()
    }

    // ---------- Today ----------
    private fun refreshToday() {
        val goal = Store.goalHours(this)
        val min = Store.studyMin(this)
        findViewById<TextView>(R.id.todayHours).text = String.format(Locale.US, "%.1f / %d h", min / 60.0, goal)
        findViewById<ProgressBar>(R.id.todayProgress).progress = (min * 1000 / (goal * 60).coerceAtLeast(1)).coerceAtMost(1000)
        val leftMin = goal * 60 - min
        findViewById<TextView>(R.id.todayNote).text = when {
            leftMin <= 0 -> "Goal reached! 🔥 Anything more is a bonus."
            min == 0 -> "Start your first session. The first 25 minutes are the hardest."
            else -> "${leftMin / 60} h ${leftMin % 60} min to go. Keep going!"
        }
        stat(R.id.statStreak, Store.streak(this).toString(), "day streak")
        stat(R.id.statSessions, Store.sessions(this).toString(), "sessions")
        stat(R.id.statBlocked, Store.blocks(this).toString(), "blocked")
        findViewById<WeekChartView>(R.id.week).setData(Store.lastWeek(this), goal * 60)
    }

    private fun stat(id: Int, big: String, small: String) {
        val tv = findViewById<TextView>(id)
        val s = android.text.SpannableString("$big\n$small")
        s.setSpan(android.text.style.RelativeSizeSpan(1.7f), 0, big.length, 0)
        s.setSpan(android.text.style.StyleSpan(android.graphics.Typeface.BOLD), 0, big.length, 0)
        s.setSpan(android.text.style.ForegroundColorSpan(getColor(R.color.muted)), big.length, s.length, 0)
        tv.text = s
    }

    // ---------- Tasks ----------
    private fun loadTasks() = JSONArray(Store.tasksJson(this))

    private fun addTask(text: String) {
        val t = text.trim()
        if (t.isEmpty()) return
        val arr = loadTasks()
        if (arr.length() >= 3) {
            Toast.makeText(this, "Only 3 must-dos. Finish one first!", Toast.LENGTH_SHORT).show(); return
        }
        arr.put(JSONObject().put("t", t).put("d", false))
        Store.setTasksJson(this, arr.toString())
        refreshTasks()
    }

    private fun refreshTasks() {
        val list = findViewById<LinearLayout>(R.id.taskList)
        list.removeAllViews()
        val arr = loadTasks()
        if (arr.length() == 0) {
            list.addView(TextView(this).apply {
                text = "Add the 3 things that would make today a win."
                setTextColor(getColor(R.color.muted))
            })
            return
        }
        for (i in 0 until arr.length()) {
            val o = arr.getJSONObject(i)
            val row = LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL; setPadding(0, 6, 0, 6) }
            val cb = CheckBox(this).apply {
                text = o.getString("t")
                textSize = 16f
                isChecked = o.getBoolean("d")
                paintFlags = if (isChecked) paintFlags or Paint.STRIKE_THRU_TEXT_FLAG else paintFlags and Paint.STRIKE_THRU_TEXT_FLAG.inv()
                setOnCheckedChangeListener { _, checked ->
                    val a = loadTasks(); a.getJSONObject(i).put("d", checked)
                    Store.setTasksJson(this@MainActivity, a.toString()); refreshTasks()
                    if (checked) Toast.makeText(this@MainActivity, "Nice! ✅", Toast.LENGTH_SHORT).show()
                }
                layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
            }
            val del = TextView(this).apply {
                text = "✕"; textSize = 16f; setPadding(24, 8, 8, 8); setTextColor(getColor(R.color.muted))
                setOnClickListener {
                    val a = loadTasks(); a.remove(i)
                    Store.setTasksJson(this@MainActivity, a.toString()); refreshTasks()
                }
            }
            row.addView(cb); row.addView(del)
            list.addView(row)
        }
    }
}
