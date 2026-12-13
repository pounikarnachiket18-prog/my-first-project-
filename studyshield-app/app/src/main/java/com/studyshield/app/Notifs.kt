package com.studyshield.app

import android.app.AlarmManager
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import java.util.Calendar

object Notifs {
    private const val CHANNEL = "motivation"
    const val TIMER_ID = 1
    const val NUDGE_ID = 2

    fun show(c: Context, id: Int, title: String, text: String) {
        val nm = c.getSystemService(NotificationManager::class.java)
        nm.createNotificationChannel(
            NotificationChannel(CHANNEL, "Motivation and timer", NotificationManager.IMPORTANCE_DEFAULT)
        )
        val open = PendingIntent.getActivity(
            c, 0, Intent(c, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        val n = Notification.Builder(c, CHANNEL)
            .setSmallIcon(R.drawable.ic_shield)
            .setColor(0xFFF5B83D.toInt())
            .setContentTitle(title)
            .setContentText(text)
            .setStyle(Notification.BigTextStyle().bigText(text))
            .setContentIntent(open)
            .setAutoCancel(true)
            .build()
        try { nm.notify(id, n) } catch (e: SecurityException) { /* notifications not allowed */ }
    }

    /** Turn on the hourly reminder. Safe to call many times. */
    fun scheduleHourly(c: Context) {
        val pi = PendingIntent.getBroadcast(
            c, 2, Intent(c, NudgeReceiver::class.java), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        c.getSystemService(AlarmManager::class.java).setInexactRepeating(
            AlarmManager.RTC_WAKEUP, System.currentTimeMillis() + AlarmManager.INTERVAL_HOUR,
            AlarmManager.INTERVAL_HOUR, pi
        )
    }
}

/** Every hour: a motivation line, unless you're already studying or it's night time. */
class NudgeReceiver : BroadcastReceiver() {
    override fun onReceive(c: Context, i: Intent) {
        if (!Store.nudges(c) || Store.timerMode(c) != null) return
        val hour = Calendar.getInstance().get(Calendar.HOUR_OF_DAY)
        if (hour < 7 || hour >= 23) return
        val q = Quotes.random()
        val left = Store.daysLeft(c)
        val title = if (left >= 0) "$left days to ${Store.examName(c)}" else "Keep going 💪"
        val done = Store.studyMin(c) / 60.0
        Notifs.show(
            c, Notifs.NUDGE_ID, title,
            "\"${q.first}\"\nToday so far: " + String.format("%.1f of %d h.", done, Store.goalHours(c))
        )
    }
}

/** After the phone restarts, switch the reminders and a running timer back on. */
class BootReceiver : BroadcastReceiver() {
    override fun onReceive(c: Context, i: Intent) {
        if (i.action != Intent.ACTION_BOOT_COMPLETED) return
        Notifs.scheduleHourly(c)
        val mode = Store.timerMode(c) ?: return
        if (Store.timerEnd(c) <= System.currentTimeMillis()) Timer.finished(c)
        else {
            // Re-arm the alarm for the time that is left.
            val left = Store.timerEnd(c)
            Store.setTimer(c, mode, Store.timerStart(c), left, Store.timerMinutes(c))
            val am = c.getSystemService(AlarmManager::class.java)
            am.setAndAllowWhileIdle(
                AlarmManager.RTC_WAKEUP, left,
                PendingIntent.getBroadcast(c, 1, Intent(c, TimerReceiver::class.java),
                    PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
            )
        }
    }
}
