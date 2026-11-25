package com.belajar.cpns.data

import android.content.Context
import android.media.AudioAttributes
import android.media.SoundPool
import com.belajar.cpns.R

/**
 * Efek suara pendek setelah menjawab dan saat sesi selesai (file di res/raw, dibuat oleh tools/make_sfx.py).
 * Dimuat sekali per aplikasi; [enabled] dibaca setiap kali supaya sakelar di Pengaturan langsung berlaku.
 */
class SoundEffects(context: Context, private val enabled: () -> Boolean) {

    enum class Kind { CORRECT, WRONG, COMPLETE }

    private val pool: SoundPool = SoundPool.Builder()
        .setMaxStreams(2)
        .setAudioAttributes(
            AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_GAME)
                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                .build()
        )
        .build()

    private val ids: Map<Kind, Int> = mapOf(
        Kind.CORRECT to pool.load(context, R.raw.sfx_correct, 1),
        Kind.WRONG to pool.load(context, R.raw.sfx_wrong, 1),
        Kind.COMPLETE to pool.load(context, R.raw.sfx_complete, 1)
    )

    fun play(kind: Kind) {
        if (!enabled()) return
        ids[kind]?.let { pool.play(it, VOLUME, VOLUME, 1, 0, 1f) }
    }

    private companion object {
        const val VOLUME = 0.8f
    }
}
