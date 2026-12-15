import SwiftUI
#if os(iOS)
import AVFoundation
import UIKit
#endif

@main
struct TheResidencyApp: App {
    init() {
        #if os(iOS)
        // Play through the speaker even with the silent switch on, and allow the mic / audio interface for live sets.
        let session = AVAudioSession.sharedInstance()
        try? session.setCategory(.playAndRecord, mode: .default, options: [.defaultToSpeaker, .allowBluetoothA2DP, .mixWithOthers])
        try? session.setActive(true)
        #endif
    }

    var body: some Scene {
        WindowGroup {
            GameView()
                .ignoresSafeArea()
                .background(Color.black)
                #if os(iOS)
                .statusBarHidden(true)
                .persistentSystemOverlays(.hidden)
                .onAppear { UIApplication.shared.isIdleTimerDisabled = true }   // the screen stays on during a set
                #else
                .frame(minWidth: 1024, minHeight: 700)
                #endif
        }
        #if os(macOS)
        .windowStyle(.hiddenTitleBar)
        #endif
    }
}
