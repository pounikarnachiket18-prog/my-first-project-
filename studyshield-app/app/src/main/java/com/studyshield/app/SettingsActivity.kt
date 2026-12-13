package com.studyshield.app

import android.app.Activity
import android.app.DatePickerDialog
import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.Switch
import android.widget.TextView
import android.widget.Toast
import java.text.DateFormat
import java.util.Calendar
import java.util.Locale

class SettingsActivity : Activity() {

    private val challenge = "I am choosing reels over my dream"
    private lateinit var examDate: String
    private var loading = true

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_settings)

        val name = findViewById<EditText>(R.id.name)
        val examName = findViewById<EditText>(R.id.examName)
        val dateBtn = findViewById<Button>(R.id.examDate)
        val goal = findViewById<EditText>(R.id.goal)
        val focus = findViewById<EditText>(R.id.focus)
        val brk = findViewById<EditText>(R.id.brk)
        val swShorts = findViewById<Switch>(R.id.swShorts)
        val swReels = findViewById<Switch>(R.id.swReels)
        val swNudges = findViewById<Switch>(R.id.swNudges)
        val challengeInput = findViewById<EditText>(R.id.challengeInput)
        findViewById<TextView>(R.id.challenge).text = challenge

        name.setText(Store.name(this))
        examName.setText(Store.examName(this))
        examDate = Store.examDate(this)
        dateBtn.text = prettyDate(examDate)
        goal.setText(Store.goalHours(this).toString())
        focus.setText(Store.focusMin(this).toString())
        brk.setText(Store.breakMin(this).toString())
        swShorts.isChecked = Store.blockShorts(this)
        swReels.isChecked = Store.blockReels(this)
        swNudges.isChecked = Store.nudges(this)
        loading = false

        dateBtn.setOnClickListener {
            val p = examDate.split("-").map { it.toInt() }
            DatePickerDialog(this, { _, y, m, d ->
                examDate = String.format(Locale.US, "%04d-%02d-%02d", y, m + 1, d)
                dateBtn.text = prettyDate(examDate)
            }, p[0], p[1] - 1, p[2]).show()
        }

        // Turning blocking OFF needs the typing challenge. Turning it ON is always free.
        val guard = { sw: Switch ->
            sw.setOnCheckedChangeListener { _, checked ->
                if (!loading && !checked && challengeInput.text.toString().trim() != challenge) {
                    sw.isChecked = true
                    Toast.makeText(this, "Type the sentence first. Do you really want this?", Toast.LENGTH_LONG).show()
                }
            }
        }
        guard(swShorts); guard(swReels)

        findViewById<Button>(R.id.btnPause).setOnClickListener {
            if (challengeInput.text.toString().trim() != challenge) {
                Toast.makeText(this, "Type the sentence first.", Toast.LENGTH_LONG).show()
            } else {
                Store.setPausedUntil(this, System.currentTimeMillis() + 15 * 60_000L)
                challengeInput.setText("")
                updatePause()
            }
        }
        updatePause()

        findViewById<Button>(R.id.btnSave).setOnClickListener {
            val g = goal.text.toString().toIntOrNull()?.coerceIn(1, 16) ?: 6
            val f = focus.text.toString().toIntOrNull()?.coerceIn(5, 180) ?: 25
            val b = brk.text.toString().toIntOrNull()?.coerceIn(1, 60) ?: 5
            Store.saveSettings(
                this, name.text.toString().trim(), examName.text.toString().trim().ifEmpty { "my exam" },
                examDate, g, f, b, swShorts.isChecked, swReels.isChecked, swNudges.isChecked
            )
            Toast.makeText(this, "Saved ✅", Toast.LENGTH_SHORT).show()
            finish()
        }
    }

    private fun updatePause() {
        val until = Store.pausedUntil(this)
        val tv = findViewById<TextView>(R.id.pauseStatus)
        tv.text = if (until > System.currentTimeMillis())
            "Paused until " + DateFormat.getTimeInstance(DateFormat.SHORT).format(until) + ". It switches back on by itself."
        else ""
    }

    private fun prettyDate(s: String): String {
        val p = s.split("-").map { it.toInt() }
        val cal = Calendar.getInstance().apply { clear(); set(p[0], p[1] - 1, p[2]) }
        return "📅  " + DateFormat.getDateInstance(DateFormat.LONG).format(cal.time)
    }
}
