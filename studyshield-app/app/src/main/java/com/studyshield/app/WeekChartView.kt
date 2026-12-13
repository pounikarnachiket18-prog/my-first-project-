package com.studyshield.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.DashPathEffect
import android.graphics.Paint
import android.graphics.RectF
import android.util.AttributeSet
import android.view.View

/** A small bar chart of study hours for the last 7 days. */
class WeekChartView(context: Context, attrs: AttributeSet?) : View(context, attrs) {
    private var data: List<Pair<String, Int>> = emptyList()
    private var goalMin = 360

    private val dp = resources.displayMetrics.density
    private val barPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val textPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = context.getColor(R.color.muted); textSize = 11 * resources.displayMetrics.scaledDensity
        textAlign = Paint.Align.CENTER
    }
    private val goalPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = 0x80F5B83D.toInt(); strokeWidth = 2 * dp; style = Paint.Style.STROKE
        pathEffect = DashPathEffect(floatArrayOf(8 * dp, 6 * dp), 0f)
    }

    fun setData(days: List<Pair<String, Int>>, goal: Int) {
        data = days; goalMin = goal.coerceAtLeast(1); invalidate()
    }

    override fun onDraw(canvas: Canvas) {
        if (data.isEmpty()) return
        val labelH = 34 * dp
        val chartH = height - labelH
        val maxMin = maxOf(goalMin * 1.25f, data.maxOf { it.second }.toFloat())
        val slot = width / data.size.toFloat()
        val barW = minOf(slot * 0.6f, 36 * dp)

        val goalY = chartH - chartH * (goalMin / maxMin)
        canvas.drawLine(0f, goalY, width.toFloat(), goalY, goalPaint)

        data.forEachIndexed { i, (label, min) ->
            val cx = slot * i + slot / 2
            val h = maxOf(3 * dp, chartH * (min / maxMin))
            barPaint.color = if (min >= goalMin) context.getColor(R.color.good) else 0xFF2A3550.toInt()
            canvas.drawRoundRect(RectF(cx - barW / 2, chartH - h, cx + barW / 2, chartH), 6 * dp, 6 * dp, barPaint)
            canvas.drawText(String.format("%.1f", min / 60f), cx, chartH + 14 * dp, textPaint)
            canvas.drawText(label, cx, chartH + 29 * dp, textPaint)
        }
    }
}
