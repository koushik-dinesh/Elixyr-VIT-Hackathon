package com.elixyr.observer

import com.facebook.react.ReactPackage
import com.facebook.react.bridge.NativeModule
import com.facebook.react.bridge.ReactApplicationContext
import com.facebook.react.uimanager.ViewManager

/**
 * React Native package registration for the Observer native module.
 *
 * Register this package in MainApplication.kt:
 *   packageList = PackageList(this).packages.apply {
 *       add(NativeBridgePackage())
 *   }
 *
 * BLOCKER: Requires NDK + Android SDK. Written for Phase 4 infrastructure.
 */
class NativeBridgePackage : ReactPackage {

    override fun createNativeModules(reactContext: ReactApplicationContext): List<NativeModule> {
        return listOf(NativeBridge(reactContext))
    }

    override fun createViewManagers(reactContext: ReactApplicationContext): List<ViewManager<*, *>> {
        return emptyList()
    }
}
