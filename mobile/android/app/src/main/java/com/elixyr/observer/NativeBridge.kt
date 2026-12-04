package com.elixyr.observer

import android.app.Activity
import android.content.Intent
import android.media.projection.MediaProjectionManager
import com.facebook.react.bridge.*
import com.facebook.react.modules.core.DeviceEventManagerModule

/**
 * React Native bridge module — exposes observer functionality to JavaScript.
 *
 * JS API (via NativeModules.ObserverModule):
 *   requestScreenCapture()         → Promise<void>  — shows system permission dialog
 *   startObserver(sessionId, token) → void
 *   stopObserver()                  → void
 *   getObserverStatus()             → Promise<ReadableMap>
 *   isAvailable()                   → boolean
 *
 * Events emitted via NativeEventEmitter:
 *   "ObserverFrameReady"   { frameB64, width, height, sessionId }
 *   "ObserverError"        { error, sessionId }
 *   "ObserverStopped"      { sessionId }
 *
 * CONSTRAINTS:
 *  - Does not automate game inputs.
 *  - Does not capture personal notifications or non-game app content.
 *  - Frame data is passed to the pipeline immediately; not stored or logged.
 *
 * BLOCKER: Requires NDK + Android SDK. Written for Phase 4 infrastructure.
 */
class NativeBridge(reactContext: ReactApplicationContext) :
    ReactContextBaseJavaModule(reactContext) {

    companion object {
        private const val MODULE_NAME = "ObserverModule"
        private const val REQUEST_CODE_CAPTURE = 1001
        private const val EVENT_FRAME_READY = "ObserverFrameReady"
        private const val EVENT_ERROR = "ObserverError"
        private const val EVENT_STOPPED = "ObserverStopped"
    }

    private var capturePromise: Promise? = null
    private var currentSessionId: String = ""

    override fun getName(): String = MODULE_NAME

    @ReactMethod
    fun isAvailable(promise: Promise) {
        // MediaProjection requires API 21+; always available on target devices
        promise.resolve(true)
    }

    @ReactMethod
    fun requestScreenCapture(promise: Promise) {
        val activity = reactApplicationContext.currentActivity ?: run {
            promise.reject("NO_ACTIVITY", "No active Android activity")
            return
        }
        capturePromise = promise
        val manager = activity.getSystemService(Activity.MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
        val permissionIntent = manager.createScreenCaptureIntent()
        activity.startActivityForResult(permissionIntent, REQUEST_CODE_CAPTURE)
    }

    fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        if (requestCode != REQUEST_CODE_CAPTURE) return
        val promise = capturePromise ?: return
        capturePromise = null

        if (resultCode == Activity.RESULT_OK && data != null) {
            // Store result codes for ObserverService start
            pendingResultCode = resultCode
            pendingResultData = data
            promise.resolve(null)
        } else {
            promise.reject("PERMISSION_DENIED", "Screen capture permission denied by user")
        }
    }

    private var pendingResultCode: Int = -1
    private var pendingResultData: Intent? = null

    @ReactMethod
    fun startObserver(sessionId: String, sessionToken: String) {
        val ctx = reactApplicationContext
        currentSessionId = sessionId

        if (pendingResultCode == -1 || pendingResultData == null) {
            emitError("No screen capture permission granted. Call requestScreenCapture first.")
            return
        }

        val intent = Intent(ctx, ObserverService::class.java).apply {
            action = ObserverService.ACTION_START
            putExtra(ObserverService.EXTRA_RESULT_CODE, pendingResultCode)
            putExtra(ObserverService.EXTRA_RESULT_DATA, pendingResultData)
        }
        ctx.startForegroundService(intent)

        // Register frame callback via ObserverModule singleton
        ObserverModule.setFrameCallback(sessionId) { frameB64, width, height ->
            emitFrameReady(frameB64, width, height, sessionId)
        }
    }

    @ReactMethod
    fun stopObserver() {
        val ctx = reactApplicationContext
        val intent = Intent(ctx, ObserverService::class.java).apply {
            action = ObserverService.ACTION_STOP
        }
        ctx.startService(intent)
        emitEvent(EVENT_STOPPED, Arguments.createMap().apply {
            putString("sessionId", currentSessionId)
        })
        currentSessionId = ""
    }

    @ReactMethod
    fun getObserverStatus(promise: Promise) {
        promise.resolve(Arguments.createMap().apply {
            putBoolean("is_running", currentSessionId.isNotEmpty())
            putString("session_id", currentSessionId.ifEmpty { null })
        })
    }

    private fun emitFrameReady(frameB64: String, width: Int, height: Int, sessionId: String) {
        emitEvent(EVENT_FRAME_READY, Arguments.createMap().apply {
            putString("frameB64", frameB64)
            putInt("width", width)
            putInt("height", height)
            putString("sessionId", sessionId)
        })
    }

    private fun emitError(message: String) {
        emitEvent(EVENT_ERROR, Arguments.createMap().apply {
            putString("error", message)
            putString("sessionId", currentSessionId)
        })
    }

    private fun emitEvent(name: String, params: WritableMap) {
        reactApplicationContext
            .getJSModule(DeviceEventManagerModule.RCTDeviceEventEmitter::class.java)
            .emit(name, params)
    }
}

/** Singleton frame-callback registry shared between ObserverService and NativeBridge. */
object ObserverModule {
    private var callback: ((String, Int, Int) -> Unit)? = null
    private var sessionId: String = ""

    fun setFrameCallback(sid: String, cb: (String, Int, Int) -> Unit) {
        sessionId = sid
        callback = cb
    }

    fun invokeCallback(frameB64: String, width: Int, height: Int) {
        callback?.invoke(frameB64, width, height)
    }

    fun clearCallback() {
        callback = null
        sessionId = ""
    }
}
