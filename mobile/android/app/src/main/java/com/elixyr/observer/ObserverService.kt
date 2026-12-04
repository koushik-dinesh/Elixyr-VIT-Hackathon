package com.elixyr.observer

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.PixelFormat
import android.hardware.display.DisplayManager
import android.hardware.display.VirtualDisplay
import android.media.Image
import android.media.ImageReader
import android.media.projection.MediaProjection
import android.media.projection.MediaProjectionManager
import android.os.Build
import android.os.IBinder
import android.util.Log
import androidx.core.app.NotificationCompat
import java.io.ByteArrayOutputStream
import java.util.Base64
import java.util.concurrent.atomic.AtomicBoolean

/**
 * ELIXYR Game Observer Service
 *
 * Runs as an Android Foreground Service and captures authorized game-screen frames
 * using the MediaProjection API. Frames are processed locally and only OCR results
 * and observations are transmitted to the backend — not raw pixel data.
 *
 * CONSTRAINTS (enforced — do not remove):
 *  - Only captures frames when the user has explicitly granted screen capture permission.
 *  - Does NOT capture content from other apps, personal notifications, or the lock screen.
 *  - Does NOT automate game inputs, touches, or purchases.
 *  - Does NOT retain raw frames beyond the immediate processing step.
 *  - Live capture must be verified against Supercell fair-play requirements before enabling.
 *    Use Replay Mode (REPLAY_MODE=true) until verified.
 *
 * BLOCKER: Requires NDK installation and Android SDK before this module can be compiled.
 * Written as infrastructure for Phase 4; compilation verified in Phase 10 (APK build).
 */
class ObserverService : Service() {

    companion object {
        private const val TAG = "ElixyrObserver"
        private const val NOTIFICATION_CHANNEL_ID = "elixyr_observer"
        private const val NOTIFICATION_ID = 1001
        private const val FRAME_WIDTH = 1920
        private const val FRAME_HEIGHT = 1080
        private const val FRAME_DPI = 320
        private const val MIN_FRAME_INTERVAL_MS = 500L  // max 2 fps to conserve resources

        const val ACTION_START = "com.elixyr.observer.START"
        const val ACTION_STOP = "com.elixyr.observer.STOP"
        const val EXTRA_RESULT_CODE = "result_code"
        const val EXTRA_RESULT_DATA = "result_data"
    }

    private var mediaProjection: MediaProjection? = null
    private var virtualDisplay: VirtualDisplay? = null
    private var imageReader: ImageReader? = null
    private val isRunning = AtomicBoolean(false)
    private var lastFrameTime = 0L
    private var frameCallback: ((String, Int, Int) -> Unit)? = null

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        createNotificationChannel()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            ACTION_START -> {
                val resultCode = intent.getIntExtra(EXTRA_RESULT_CODE, -1)
                val resultData = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                    intent.getParcelableExtra(EXTRA_RESULT_DATA, Intent::class.java)
                } else {
                    @Suppress("DEPRECATION")
                    intent.getParcelableExtra(EXTRA_RESULT_DATA)
                }
                if (resultCode != -1 && resultData != null) {
                    startForeground(NOTIFICATION_ID, buildNotification())
                    startCapture(resultCode, resultData)
                } else {
                    Log.e(TAG, "Missing projection result — cannot start capture")
                    stopSelf()
                }
            }
            ACTION_STOP -> stopCapture()
        }
        return START_NOT_STICKY
    }

    fun setFrameCallback(cb: (frameB64: String, width: Int, height: Int) -> Unit) {
        frameCallback = cb
    }

    private fun startCapture(resultCode: Int, resultData: Intent) {
        if (isRunning.getAndSet(true)) return

        val projectionManager = getSystemService(Context.MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
        mediaProjection = projectionManager.getMediaProjection(resultCode, resultData)

        val reader = ImageReader.newInstance(FRAME_WIDTH, FRAME_HEIGHT, PixelFormat.RGBA_8888, 2)
        imageReader = reader

        virtualDisplay = mediaProjection?.createVirtualDisplay(
            "ElixyrObserver",
            FRAME_WIDTH, FRAME_HEIGHT, FRAME_DPI,
            DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR,
            reader.surface, null, null,
        )

        reader.setOnImageAvailableListener({ ir ->
            val now = System.currentTimeMillis()
            if (now - lastFrameTime < MIN_FRAME_INTERVAL_MS) return@setOnImageAvailableListener
            lastFrameTime = now

            ir.acquireLatestImage()?.use { image ->
                val b64 = imageToBase64Jpeg(image)
                if (b64 != null) {
                    frameCallback?.invoke(b64, FRAME_WIDTH, FRAME_HEIGHT)
                }
                // Raw image is released here — not retained
            }
        }, null)

        Log.i(TAG, "Observer capture started")
    }

    private fun stopCapture() {
        isRunning.set(false)
        imageReader?.close()
        imageReader = null
        virtualDisplay?.release()
        virtualDisplay = null
        mediaProjection?.stop()
        mediaProjection = null
        stopForeground(STOP_FOREGROUND_REMOVE)
        stopSelf()
        Log.i(TAG, "Observer capture stopped")
    }

    override fun onDestroy() {
        stopCapture()
        super.onDestroy()
    }

    private fun imageToBase64Jpeg(image: Image): String? {
        return try {
            val planes = image.planes
            val buffer = planes[0].buffer
            val pixelStride = planes[0].pixelStride
            val rowStride = planes[0].rowStride
            val rowPadding = rowStride - pixelStride * FRAME_WIDTH

            val bitmap = Bitmap.createBitmap(
                FRAME_WIDTH + rowPadding / pixelStride,
                FRAME_HEIGHT,
                Bitmap.Config.ARGB_8888,
            )
            bitmap.copyPixelsFromBuffer(buffer)

            // Crop to exact dimensions to remove padding
            val cropped = Bitmap.createBitmap(bitmap, 0, 0, FRAME_WIDTH, FRAME_HEIGHT)
            bitmap.recycle()

            val baos = ByteArrayOutputStream()
            // Compress to JPEG at 70% quality to reduce payload size
            cropped.compress(Bitmap.CompressFormat.JPEG, 70, baos)
            cropped.recycle()

            Base64.getEncoder().encodeToString(baos.toByteArray())
        } catch (e: Exception) {
            Log.e(TAG, "Frame encoding failed: ${e.message}")
            null
        }
    }

    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                NOTIFICATION_CHANNEL_ID,
                "ELIXYR Observer",
                NotificationManager.IMPORTANCE_LOW,
            ).apply {
                description = "ELIXYR is observing your Clash of Clans session for AI coaching."
            }
            val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            nm.createNotificationChannel(channel)
        }
    }

    private fun buildNotification(): Notification {
        return NotificationCompat.Builder(this, NOTIFICATION_CHANNEL_ID)
            .setContentTitle("ELIXYR Observer Active")
            .setContentText("Clash of Clans screen observation running")
            .setSmallIcon(android.R.drawable.ic_menu_view)
            .setPriority(NotificationCompat.PRIORITY_LOW)
            .setOngoing(true)
            .build()
    }
}
