package com.studyshield.app

import android.content.Context
import android.content.SharedPreferences
import java.util.Calendar
import java.util.Locale

/**
 * Everything the app remembers lives here, in one small file on the phone
 * (SharedPreferences). Nothing is sent to the internet.
 */
object Store {
    private fun p(c: Context): SharedPreferences =
        c.getSharedPreferences("studyshield", Context.MODE_PRIVATE)

    // ---------- Settings ----------
    fun name(c: Context) = p(c).getString("name", "") ?: ""
    fun examName(c: Context) = p(c).getString("examName", "RBI Grade A") ?: "RBI Grade A"
    fun examDate(c: Context) = p(c).getString("examDate", "2027-01-18") ?: "2027-01-18"
    fun goalHours(c: Context) = p(c).getInt("goalHours", 6)
    fun focusMin(c: Context) = p(c).getInt("focusMin", 25)
    fun breakMin(c: Context) = p(c).getInt("breakMin", 5)
    fun blockShorts(c: Context) = p(c).getBoolean("blockShorts", true)
    fun blockReels(c: Context) = p(c).getBoolean("blockReels", true)
    fun nudges(c: Context) = p(c).getBoolean("nudges", true)

    fun saveSettings(
        c: Context, name: String, examName: String, examDate: String, goal: Int, focus: Int, brk: Int,
        shorts: Boolean, reels: Boolean, nudges: Boolean
    ) {
        p(c).edit()
            .putString("name", name).putString("examName", examName).putString("examDate", examDate)
            .putInt("goalHours", goal).putInt("focusMin", focus).putInt("breakMin", brk)
            .putBoolean("blockShorts", shorts).putBoolean("blockReels", reels).putBoolean("nudges", nudges)
            .apply()
    }

    // Pause lets you switch off Shorts/Reels blocking for a short time (after the typing challenge).
    fun pausedUntil(c: Context) = p(c).getLong("pausedUntil", 0L)
    fun setPausedUntil(c: Context, t: Long) = p(c).edit().putLong("pausedUntil", t).apply()
    private fun paused(c: Context) = pausedUntil(c) > System.currentTimeMillis()
    fun shortsActive(c: Context) = blockShorts(c) && !paused(c)
    fun reelsActive(c: Context) = blockReels(c) && !paused(c)

    // ---------- Dates ----------
    fun dayKey(cal: Calendar = Calendar.getInstance()): String = String.format(
        Locale.US, "%04d-%02d-%02d",
        cal.get(Calendar.YEAR), cal.get(Calendar.MONTH) + 1, cal.get(Calendar.DAY_OF_MONTH)
    )

    fun daysLeft(c: Context): Int {
        val parts = examDate(c).split("-").map { it.toIntOrNull() ?: 1 }
        val exam = Calendar.getInstance().apply {
            clear(); set(parts[0], parts[1] - 1, parts[2])
        }
        val today = Calendar.getInstance().apply {
            set(Calendar.HOUR_OF_DAY, 0); set(Calendar.MINUTE, 0); set(Calendar.SECOND, 0); set(Calendar.MILLISECOND, 0)
        }
        return Math.round((exam.timeInMillis - today.timeInMillis) / 86_400_000.0).toInt()
    }

    // ---------- Daily stats ----------
    fun studyMin(c: Context, day: String = dayKey()) = p(c).getInt("study_$day", 0)
    fun sessions(c: Context, day: String = dayKey()) = p(c).getInt("sessions_$day", 0)
    fun blocks(c: Context, day: String = dayKey()) = p(c).getInt("blocks_$day", 0)

    fun addStudy(c: Context, minutes: Int) {
        if (minutes <= 0) return
        val d = dayKey()
        val e = p(c).edit().putInt("study_$d", studyMin(c, d) + minutes)
        if (minutes >= 10) e.putInt("sessions_$d", sessions(c, d) + 1)
        e.apply()
    }

    fun addBlock(c: Context) {
        val d = dayKey()
        p(c).edit().putInt("blocks_$d", blocks(c, d) + 1).apply()
    }

    /** Study minutes for the last 7 days, oldest first, with day letters. */
    fun lastWeek(c: Context): List<Pair<String, Int>> {
        val out = ArrayList<Pair<String, Int>>()
        for (i in 6 downTo 0) {
            val cal = Calendar.getInstance().apply { add(Calendar.DAY_OF_YEAR, -i) }
            val letter = cal.getDisplayName(Calendar.DAY_OF_WEEK, Calendar.SHORT, Locale.ENGLISH) ?: ""
            out.add(letter.take(2) to studyMin(c, dayKey(cal)))
        }
        return out
    }

    /** Days in a row (ending today or yesterday) on which you reached your goal. */
    fun streak(c: Context): Int {
        val goal = goalHours(c) * 60
        val cal = Calendar.getInstance()
        if (studyMin(c, dayKey(cal)) < goal) cal.add(Calendar.DAY_OF_YEAR, -1)
        var n = 0
        while (studyMin(c, dayKey(cal)) >= goal && n < 3650) {
            n++; cal.add(Calendar.DAY_OF_YEAR, -1)
        }
        return n
    }

    // ---------- Tasks (reset every day) ----------
    fun tasksJson(c: Context) = p(c).getString("tasks_" + dayKey(), "[]") ?: "[]"
    fun setTasksJson(c: Context, json: String) = p(c).edit().putString("tasks_" + dayKey(), json).apply()

    // ---------- Timer ----------
    fun timerMode(c: Context) = p(c).getString("timerMode", null)        // "focus", "break" or null
    fun timerStart(c: Context) = p(c).getLong("timerStart", 0L)
    fun timerEnd(c: Context) = p(c).getLong("timerEnd", 0L)
    fun timerMinutes(c: Context) = p(c).getInt("timerMinutes", 0)
    fun setTimer(c: Context, mode: String, start: Long, end: Long, minutes: Int) {
        p(c).edit().putString("timerMode", mode).putLong("timerStart", start)
            .putLong("timerEnd", end).putInt("timerMinutes", minutes).commit()
    }
    fun clearTimer(c: Context) {
        p(c).edit().remove("timerMode").remove("timerStart").remove("timerEnd").remove("timerMinutes").commit()
    }
}
