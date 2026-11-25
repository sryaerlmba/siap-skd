package com.belajar.cpns.data.prefs

import android.content.Context
import com.belajar.cpns.data.model.ApplicantCategory
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

class AppPreferences(context: Context) {

    private val prefs = context.getSharedPreferences("siap_skd_prefs", Context.MODE_PRIVATE)

    private val _category = MutableStateFlow(
        runCatching { ApplicantCategory.valueOf(prefs.getString(KEY_CATEGORY, null) ?: "") }
            .getOrDefault(ApplicantCategory.UMUM)
    )
    val category: StateFlow<ApplicantCategory> = _category.asStateFlow()

    private val _onboardingDone = MutableStateFlow(prefs.getBoolean(KEY_ONBOARDING, false))
    val onboardingDone: StateFlow<Boolean> = _onboardingDone.asStateFlow()

    /** Tanggal ujian dalam epoch millis, 0 jika belum diisi. */
    private val _examDate = MutableStateFlow(prefs.getLong(KEY_EXAM_DATE, 0L))
    val examDate: StateFlow<Long> = _examDate.asStateFlow()

    private val _extendedTime = MutableStateFlow(prefs.getBoolean(KEY_EXTENDED_TIME, false))
    val extendedTime: StateFlow<Boolean> = _extendedTime.asStateFlow()

    private val _dailyTimer = MutableStateFlow(prefs.getBoolean(KEY_DAILY_TIMER, true))
    val dailyTimer: StateFlow<Boolean> = _dailyTimer.asStateFlow()

    /** Efek suara setelah menjawab soal dan saat sesi selesai. */
    private val _soundOn = MutableStateFlow(prefs.getBoolean(KEY_SOUND, true))
    val soundOn: StateFlow<Boolean> = _soundOn.asStateFlow()

    fun setSoundOn(value: Boolean) {
        prefs.edit().putBoolean(KEY_SOUND, value).apply(); _soundOn.value = value
    }

    private val _userName = MutableStateFlow(prefs.getString(KEY_NAME, "") ?: "")
    val userName: StateFlow<String> = _userName.asStateFlow()

    /** Skala huruf halaman materi (1.0 = normal), diubah lewat cubit atau tombol A-/A+. */
    private val _readFontScale = MutableStateFlow(prefs.getFloat(KEY_READ_FONT_SCALE, 1f))
    val readFontScale: StateFlow<Float> = _readFontScale.asStateFlow()

    fun setReadFontScale(value: Float) {
        val v = value.coerceIn(MIN_FONT_SCALE, MAX_FONT_SCALE)
        prefs.edit().putFloat(KEY_READ_FONT_SCALE, v).apply(); _readFontScale.value = v
    }

    /** Id halaman materi yang sudah ditandai dibaca. */
    private val _readPages = MutableStateFlow(prefs.getStringSet(KEY_READ_PAGES, emptySet()) ?: emptySet())
    val readPages: StateFlow<Set<String>> = _readPages.asStateFlow()

    fun toggleRead(pageId: String) {
        val next = if (pageId in _readPages.value) _readPages.value - pageId else _readPages.value + pageId
        prefs.edit().putStringSet(KEY_READ_PAGES, next).apply(); _readPages.value = next
    }

    /** Pelajaran jalur belajar yang sudah selesai, id "tag:indeks" (lihat LearningPath.lessonId). */
    private val _lessonsDone = MutableStateFlow(prefs.getStringSet(KEY_LESSONS_DONE, emptySet()) ?: emptySet())
    val lessonsDone: StateFlow<Set<String>> = _lessonsDone.asStateFlow()

    private val _xpTotal = MutableStateFlow(prefs.getInt(KEY_XP_TOTAL, 0))
    val xpTotal: StateFlow<Int> = _xpTotal.asStateFlow()

    /** XP hari ini; tersimpan bersama tanggalnya (epoch day) dan kembali ke 0 saat hari berganti. */
    private val _xpToday = MutableStateFlow(xpFor(java.time.LocalDate.now().toEpochDay()))
    val xpToday: StateFlow<Int> = _xpToday.asStateFlow()

    private fun xpFor(day: Long): Int = if (prefs.getLong(KEY_XP_DAY, -1L) == day) prefs.getInt(KEY_XP_TODAY, 0) else 0

    fun completeLesson(lessonId: String?, xp: Int) {
        val day = java.time.LocalDate.now().toEpochDay()
        val today = xpFor(day) + xp
        val done = if (lessonId != null) _lessonsDone.value + lessonId else _lessonsDone.value
        prefs.edit()
            .putStringSet(KEY_LESSONS_DONE, done)
            .putInt(KEY_XP_TOTAL, _xpTotal.value + xp)
            .putLong(KEY_XP_DAY, day).putInt(KEY_XP_TODAY, today)
            .apply()
        _lessonsDone.value = done; _xpTotal.value += xp; _xpToday.value = today
    }

    fun clearLearning() {
        prefs.edit().remove(KEY_LESSONS_DONE).remove(KEY_XP_TOTAL).remove(KEY_XP_DAY).remove(KEY_XP_TODAY).apply()
        _lessonsDone.value = emptySet(); _xpTotal.value = 0; _xpToday.value = 0
    }

    fun setCategory(value: ApplicantCategory) {
        prefs.edit().putString(KEY_CATEGORY, value.name).apply(); _category.value = value
    }

    fun markOnboardingDone() {
        prefs.edit().putBoolean(KEY_ONBOARDING, true).apply(); _onboardingDone.value = true
    }

    fun setExamDate(epochMillis: Long) {
        prefs.edit().putLong(KEY_EXAM_DATE, epochMillis).apply(); _examDate.value = epochMillis
    }

    fun setExtendedTime(value: Boolean) {
        prefs.edit().putBoolean(KEY_EXTENDED_TIME, value).apply(); _extendedTime.value = value
    }

    fun setDailyTimer(value: Boolean) {
        prefs.edit().putBoolean(KEY_DAILY_TIMER, value).apply(); _dailyTimer.value = value
    }

    fun setUserName(value: String) {
        prefs.edit().putString(KEY_NAME, value).apply(); _userName.value = value
    }

    companion object {
        private const val KEY_CATEGORY = "category"
        private const val KEY_ONBOARDING = "onboarding_done"
        private const val KEY_EXAM_DATE = "exam_date"
        private const val KEY_EXTENDED_TIME = "extended_time"
        private const val KEY_DAILY_TIMER = "daily_timer"
        private const val KEY_NAME = "user_name"
        private const val KEY_READ_PAGES = "read_pages"
        private const val KEY_READ_FONT_SCALE = "read_font_scale"
        private const val KEY_LESSONS_DONE = "lessons_done"
        private const val KEY_SOUND = "sound_on"
        private const val KEY_XP_TOTAL = "xp_total"
        private const val KEY_XP_DAY = "xp_day"
        private const val KEY_XP_TODAY = "xp_today"
        const val MIN_FONT_SCALE = 0.8f
        const val MAX_FONT_SCALE = 1.8f
    }
}
