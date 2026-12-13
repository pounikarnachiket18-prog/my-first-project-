package com.studyshield.app

import android.app.AlarmManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Build

/**
 * The focus timer. The end time is saved, and Android's alarm clock wakes the app
 * when it is reached, so the timer keeps going even if you close the app.
 */
object Timer {
    fun start(c: Context, mode: String) {
        val minutes = if (mode == "break") Store.breakMin(c) else Store.focusMin(c)
        val now = System.currentTimeMillis()
        val end = now + minutes * 60_000L
        Store.setTimer(c, mode, now, end, minutes)
        val am = c.getSystemService(AlarmManager::class.java)
        val pi = alarmIntent(c)
        if (Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms()) {
            am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, end, pi)
        } else {
            am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, end, pi)
        }
    }

    /** Stop early. Minutes already studied still count. */
    fun stop(c: Context) {
        if (Store.timerMode(c) == "focus") {
            Store.addStudy(c, ((System.currentTimeMillis() - Store.timerStart(c)) / 60_000L).toInt())
        }
        Store.clearTimer(c)
        c.getSystemService(AlarmManager::class.java).cancel(alarmIntent(c))
    }

    /** Called when the alarm rings. */
    fun finished(c: Context) {
        when (Store.timerMode(c)) {
            "focus" -> {
                Store.addStudy(c, Store.timerMinutes(c))
                val today = Store.studyMin(c) / 60.0
                Notifs.show(
                    c, Notifs.TIMER_ID, "Focus session done! 🎯",
                    String.format("Today: %.1f of %d h. Your %d-minute break has started.", today, Store.goalHours(c), Store.breakMin(c))
                )
                start(c, "break")
            }
            "break" -> {
                Store.clearTimer(c)
                Notifs.show(c, Notifs.TIMER_ID, "Break over ⏰", "Back to the books. Tap to start your next focus session.")
            }
        }
    }

    private fun alarmIntent(c: Context): PendingIntent = PendingIntent.getBroadcast(
        c, 1, Intent(c, TimerReceiver::class.java),
        PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
    )
}

class TimerReceiver : BroadcastReceiver() {
    override fun onReceive(c: Context, i: Intent) = Timer.finished(c)
}
